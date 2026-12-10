"""Product Database access for the Camunda 8 job workers (PyMySQL + TiDB).

Every public function is named after a job type in F1/F2. Each takes the process variables
as a dict and returns a dict of variables to send back to Camunda, so it can be dropped
straight into a pyzeebe @worker.task handler.

TiDB may ignore CHECK constraints on Starter, so the rules are checked here as well.
"""
import json
import os
from contextlib import contextmanager
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import certifi
import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor

load_dotenv()

# ----------------------------------------------------------------- connection

def get_conn():
    return pymysql.connect(
        host=os.environ["TIDB_HOST"],
        port=int(os.getenv("TIDB_PORT", "4000")),
        user=os.environ["TIDB_USER"],
        password=os.environ["TIDB_PASSWORD"],
        database=os.getenv("TIDB_DB_NAME", "food_network"),
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        ssl_ca=os.getenv("CA_PATH") or certifi.where(),
        cursorclass=DictCursor,
        autocommit=False,
    )


@contextmanager
def tx():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def audit(cur, product_id, action, actor, key=None, detail=None):
    cur.execute(
        "INSERT INTO audit_log (product_id, action, actor, process_instance_key, detail) "
        "VALUES (%s,%s,%s,%s,%s)",
        (product_id, action, actor, key, json.dumps(detail, default=str) if detail else None),
    )


def _d(v):
    """'2026-12-10' or date -> date, None stays None."""
    if v in (None, ""):
        return None
    return v if isinstance(v, date) else date.fromisoformat(str(v)[:10])


def _money(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ===================== F1: Listing and Verification =====================

def _yes(value) -> bool:
    """Form radios send "yes"/"no" strings; checkboxes send True/False.
    (bool("no") is True in Python, so a plain bool() is wrong for radios.)"""
    return value is True or str(value).strip().lower() in {"yes", "true"}


def approve_listing(v: dict) -> dict:
    """Job type approveListing ('Approve product listing').
    Marketplace rule: a producer can't have two approved listings with the same name
    (stops accidental double submissions). Reads only."""
    name = (v.get("productName") or "").strip()
    with tx() as cur:
        cur.execute(
            "SELECT product_id FROM products WHERE producer_id=%s AND LOWER(product_name)=LOWER(%s) "
            "AND listing_approved = TRUE",
            (v.get("producerId", 1), name),
        )
        duplicate = cur.fetchone()
    if duplicate:
        return {"approval": False,
                "approvalReason": f"You already have a listing called '{name}' (product {duplicate['product_id']})"}
    return {"approval": True, "approvalReason": None}


def record_listing_outcome(v: dict, outcome: str, key: int | None = None) -> dict:
    """Job types SendProductAccept ('live') and SendProductRejection ('rejected').
    Writes the notice sent to the producer to the audit trail (LESP P2)."""
    if outcome == "live":
        message = f"'{v.get('productName')}' is now live on the marketplace"
    else:
        reason = v.get("verificationReason") or v.get("approvalReason") or "Organic certificate could not be verified"
        message = f"'{v.get('productName')}' was not published: {reason}"
    with tx() as cur:
        audit(cur, v.get("productId"),
              "PRODUCER_NOTIFIED_LIVE" if outcome == "live" else "LISTING_REJECTED",
              f"worker:{'SendProductAccept' if outcome == 'live' else 'SendProductRejection'}",
              key, {"producerId": v.get("producerId", 1), "message": message})
    return {"producerNotified": True, "producerMessage": message,
            "productStatus": "live" if outcome == "live" else "rejected"}


def db_save_listing(v: dict, key: int | None = None) -> dict:
    """Job type DB-SaveListing ('Save product data and publish').
    Only reached after Listing Approved? = yes, so the record is final."""
    seasonal = _yes(v.get("isSeasonal"))
    with tx() as cur:
        cur.execute(
            "INSERT INTO products (producer_id, process_instance_key, product_name, category, "
            "normal_price, selling_price, quantity, best_before_date, use_by_date, is_seasonal, "
            "sale_end_date, season_start_date, season_end_date, "
            "allergen_information_confirmed, organic_claim, organic_verified, "
            "certificate_verified_by, certificate_attempts, listing_approved) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (
                v.get("producerId", 1),                  # check: is producerId a process variable?
                key,
                v["productName"], v["category"],
                _money(v["price"]), _money(v["price"]),
                int(v.get("quantity", 0)),
                _d(v.get("bestBeforeDate")), _d(v.get("useByDate")),
                seasonal, _d(v.get("saleEndDate")),
                # F1 form "Season start/end date" -> used by F2's seasonal checks
                _d(v.get("availabilityStart")) if seasonal else None,
                _d(v.get("availabilityEnd")) if seasonal else None,
                bool(v.get("allergenInformationConfirmed")),
                bool(v.get("organicClaim")),
                _organic_verified(v),
                # 3 failed calls -> Manual Verify Certificate (Marketplace Admin lane)
                (("admin" if (v.get("Retried") or 0) >= 3 else "service")
                 if v.get("organicClaim") else None),
                min(int(v.get("Retried") or 0), 3),
                bool(v.get("approval", True)),
            ),
        )
        pid = cur.lastrowid
        audit(cur, pid, "LISTING_SAVED", "worker:DB-SaveListing", key)
    return {"productId": pid, "productStatus": "live"}

def _organic_verified(v):
    if not v.get("organicClaim"):
        return None
    if v.get("Verified") is True:                       # service said valid
        return True
    return v.get("certificateDecision") == "verified"   # admin said valid


# ========== F2 (producer update path): inventory_update_submitted ==========

def validate_inventory_update(v: dict) -> dict:
    """Job type validate-inventory-update. Saves nothing."""
    msgs = []
    with tx() as cur:
        cur.execute("SELECT producer_id, use_by_date FROM products WHERE product_id=%s",
                    (v.get("productId"),))
        p = cur.fetchone()
    if p is None:
        return {"updateValid": False, "validationMessage": "Product not found"}
    if v.get("producerId") is not None and int(v["producerId"]) != p["producer_id"]:
        return {"updateValid": False, "validationMessage": "You can only update your own products"}

    qty = v.get("quantity")
    start, end, sale = _d(v.get("seasonStartDate")), _d(v.get("seasonEndDate")), _d(v.get("saleEndDate"))
    if qty is None or int(qty) < 0:
        msgs.append("Quantity must be 0 or more")
    if start and end and end < start:
        msgs.append("Season end must be on or after season start")
    if sale and end and sale < end:
        msgs.append("Sale end date must be on or after season end")
    if sale and p["use_by_date"] and sale > p["use_by_date"]:
        msgs.append("Sale end date can't be after the use-by date")
    das = v.get("discountAfterSeason")
    if das not in ("yes", "no"):
        msgs.append("Choose yes or no for discount after season")
    elif das == "yes":
        pct = v.get("discountPercentage")
        if pct is None or int(pct) != float(pct) or not 1 <= int(pct) <= 99:
            msgs.append("Discount must be a whole number from 1 to 99")
    return {"updateValid": not msgs, "validationMessage": "; ".join(msgs)}


def calculate_price_and_availability(normal_price, quantity, listing_approved, season_start,
                                     season_end, sale_cutoff, discount_after_season,
                                     discount_percentage, today=None) -> dict:
    """Shared rule for determine-product-availability and the daily review branches.
    Discounts are always worked out from the normal price (never a discounted one)."""
    today = today or date.today()
    normal = _money(normal_price)
    if sale_cutoff and today > sale_cutoff:                          # Past permitted sale date?
        return {"sellingPrice": float(normal), "productAvailable": False}
    if int(quantity) <= 0 or not listing_approved:                  # Stock remaining and listing approved?
        return {"sellingPrice": float(normal), "productAvailable": False}
    started = season_start is None or season_start <= today
    if season_end and today > season_end and discount_after_season == "yes":   # Season ended? + Discount authorized?
        price = _money(normal * (1 - Decimal(int(discount_percentage)) / 100))
        return {"sellingPrice": float(price), "productAvailable": True}
    return {"sellingPrice": float(normal), "productAvailable": started}


def _cutoff(sale_end, use_by):
    dates = [d for d in (sale_end, use_by) if d]
    return min(dates) if dates else None


def determine_product_availability(v: dict) -> dict:
    """Job type determine-product-availability."""
    with tx() as cur:
        cur.execute("SELECT normal_price, listing_approved, use_by_date FROM products WHERE product_id=%s",
                    (v["productId"],))
        p = cur.fetchone()
    return calculate_price_and_availability(
        p["normal_price"], v["quantity"], p["listing_approved"],
        _d(v.get("seasonStartDate")), _d(v.get("seasonEndDate")),
        _cutoff(_d(v.get("saleEndDate")), p["use_by_date"]),
        v.get("discountAfterSeason"), v.get("discountPercentage"),
    )


def save_inventory_and_availability(v: dict, key=None) -> dict:
    """Job type save-inventory-and-availability. Returns updateSaved (+ saveMessage).
    updateRequestId makes it idempotent: a re-sent message is not applied twice."""
    rid = v["updateRequestId"]
    pct = v.get("discountPercentage") if v.get("discountAfterSeason") == "yes" else None  # declined -> clear
    try:
        with tx() as cur:
            cur.execute("SELECT update_outcome FROM inventory_updates WHERE update_request_id=%s", (rid,))
            prev = cur.fetchone()
            if prev and prev["update_outcome"] == "saved":
                return {"updateSaved": True, "saveMessage": ""}           # already applied
            if not prev:
                cur.execute("INSERT INTO inventory_updates (update_request_id, product_id, producer_id, submitted) "
                            "VALUES (%s,%s,%s,%s)",
                            (rid, v["productId"], v.get("producerId", 1), json.dumps(v, default=str)))
            cur.execute(
                "UPDATE products SET quantity=%s, season_start_date=%s, season_end_date=%s, sale_end_date=%s, "
                "discount_after_season=%s, discount_percentage=%s, selling_price=%s, product_available=%s, "
                "version=version+1 WHERE product_id=%s",
                (int(v["quantity"]), _d(v.get("seasonStartDate")), _d(v.get("seasonEndDate")),
                 _d(v.get("saleEndDate")), v["discountAfterSeason"], pct,
                 v["sellingPrice"], bool(v["productAvailable"]), v["productId"]),
            )
            cur.execute("UPDATE inventory_updates SET update_outcome='saved' WHERE update_request_id=%s", (rid,))
            audit(cur, v["productId"], "INVENTORY_SAVED", f"producer:{v.get('producerId', 1)}", key,
                  {"quantity": v["quantity"], "sellingPrice": v["sellingPrice"]})
        return {"updateSaved": True, "saveMessage": ""}
    except pymysql.MySQLError as e:
        return {"updateSaved": False, "saveMessage": f"Your update could not be saved ({e.args[0]})"}


def record_update_outcome(v: dict, outcome: str) -> dict:
    """Call from the send-* workers: send-inventory-validation-feedback ('invalid'),
    send-inventory-save-failure ('save_failed'), send-inventory-update-confirmation ('saved')."""
    msg = v.get("validationMessage") if outcome == "invalid" else v.get("saveMessage")
    with tx() as cur:
        cur.execute(
            "INSERT INTO inventory_updates (update_request_id, product_id, producer_id, submitted, update_outcome, message) "
            "VALUES (%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE update_outcome=VALUES(update_outcome), message=VALUES(message)",
            (v["updateRequestId"], v["productId"], v.get("producerId", 1), json.dumps(v, default=str), outcome, msg),
        )
        if outcome == "save_failed":
            audit(cur, v["productId"], "SAVE_FAILED", "worker:send-inventory-save-failure", None, {"message": msg})
    return {"updateOutcome": outcome}


def record_save_action(update_request_id: str, save_action: str):
    """After 'Review save failure and choose action' (saveAction = retry/cancel)."""
    with tx() as cur:
        cur.execute("UPDATE inventory_updates SET save_action=%s WHERE update_request_id=%s",
                    (save_action, update_request_id))


# ============ F2 (daily timer R/P1D): Daily Availability check ============

def load_products_for_review(_: dict | None = None) -> dict:
    """Job type load-products-for-review. Returns products = [] when none."""
    with tx() as cur:
        cur.execute("SELECT product_id FROM products ORDER BY product_id")
        return {"products": [{"productId": r["product_id"]} for r in cur.fetchall()]}


def recalculate_seasonal_availability(v: dict) -> dict:
    """Job type recalculate-seasonal-availability ('Check stock, seasonal dates, and sale cut-off')."""
    with tx() as cur:
        cur.execute("SELECT * FROM products WHERE product_id=%s", (v["productId"],))
        p = cur.fetchone()
    today = date.today()
    cutoff = _cutoff(p["sale_end_date"], p["use_by_date"])
    return {
        "saleCutoffPassed": bool(cutoff and today > cutoff),
        "stockAndListingEligible": p["quantity"] > 0 and bool(p["listing_approved"]),
        "seasonEnded": bool(p["season_end_date"] and today > p["season_end_date"]),
        "discountAfterSeason": p["discount_after_season"],
        "discountPercentage": p["discount_percentage"],
        "normalPrice": float(p["normal_price"]),
        "seasonStartDate": str(p["season_start_date"]) if p["season_start_date"] else None,
        "recordVersion": p["version"],
    }


# These three only prepare values; the BPMN says "do not write to storage here".
def mark_product_unavailable(v: dict) -> dict:
    return {"productAvailable": False}


def set_normal_price_and_availability(v: dict) -> dict:
    start = _d(v.get("seasonStartDate"))
    return {"sellingPrice": v["normalPrice"], "productAvailable": start is None or start <= date.today()}


def apply_agreed_discounted_price(v: dict) -> dict:
    pct = int(v["discountPercentage"])
    if not 1 <= pct <= 99:
        raise ValueError("Discount must be 1-99 %")
    price = _money(Decimal(str(v["normalPrice"])) * (1 - Decimal(pct) / 100))
    return {"sellingPrice": float(price), "productAvailable": True}


def save_seasonal_availability(v: dict, key=None) -> dict:
    """Job type save-seasonal-availability. Keeps normal price, stock and dates.
    If the record changed during the review (version moved), recalculate and try again."""
    for _ in range(2):
        with tx() as cur:
            cur.execute(
                "UPDATE products SET selling_price=COALESCE(%s, selling_price), product_available=%s, "
                "version=version+1 WHERE product_id=%s AND version=%s",
                (v.get("sellingPrice"), bool(v["productAvailable"]), v["productId"], v["recordVersion"]),
            )
            if cur.rowcount == 1:
                audit(cur, v["productId"],
                      "MARKED_AVAILABLE" if v["productAvailable"] else "MARKED_UNAVAILABLE",
                      "worker:save-seasonal-availability", key, {"sellingPrice": v.get("sellingPrice")})
                return {"availabilitySaved": True}
        v = {**v, **_recalc_from_db(v["productId"])}   # record changed: reload and recalculate
    raise RuntimeError("Product kept changing during review")  # Camunda raises an incident


def _recalc_from_db(product_id) -> dict:
    with tx() as cur:
        cur.execute("SELECT * FROM products WHERE product_id=%s", (product_id,))
        p = cur.fetchone()
    r = calculate_price_and_availability(
        p["normal_price"], p["quantity"], p["listing_approved"], p["season_start_date"],
        p["season_end_date"], _cutoff(p["sale_end_date"], p["use_by_date"]),
        p["discount_after_season"], p["discount_percentage"])
    return {**r, "recordVersion": p["version"]}


if __name__ == "__main__":
    with tx() as cur:
        cur.execute("SELECT VERSION() AS v")
        print("Connected:", cur.fetchone()["v"])
        cur.execute("SHOW TABLES")
        print("Tables:", [list(r.values())[0] for r in cur.fetchall()])

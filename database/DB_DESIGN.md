# Product Database Design (TiDB / MySQL)

Both BPMNs point to one data store: F1 calls it **Product Database** and F2 calls it
**Product records**. This database is that store. Camunda 8 keeps the process state;
this database only keeps business data. Each column is named after the matching Camunda
variable (`productName` becomes `product_name`).

## Tables (4)

| Table | Holds | Comes from |
|---|---|---|
| `producers` | Business name and email | i* actor Producer; F2 checks the producer owns the product |
| `products` | One row per approved listing, kept up to date by F2 | i* resource "Product listing and availability"; F1 `DB-SaveListing`; F2 save tasks |
| `inventory_updates` | One row per `inventory_update_submitted` message, with its outcome | F2 producer pool: `updateRequestId`, `updateOutcome`, `saveAction` |
| `audit_log` | Every change: who, what, which process instance | i* SR task "Record Audit Trail" and softgoal "Transparent audit trail" |

F1 only saves a listing after `Listing Approved?` = yes, so every row in `products`
has already passed `Validate Product Info`.

## Job types and the DB functions behind them (`db.py`)

| BPMN | Job type | Function | Reads/writes |
|---|---|---|---|
| F1 Save product data and publish | `DB-SaveListing` | `db_save_listing` | Inserts product |
| F2 Validate inventory update | `validate-inventory-update` | `validate_inventory_update` | Reads only |
| F2 Determine selling price and availability | `determine-product-availability` | `determine_product_availability` | Reads only |
| F2 Save inventory, pricing and availability | `save-inventory-and-availability` | `save_inventory_and_availability` | Updates product, logs request |
| F2 Send validation / save failure / confirmation | `send-inventory-*` | `record_update_outcome` | Logs outcome |
| F2 Load products for review | `load-products-for-review` | `load_products_for_review` | Reads only |
| F2 Check stock, seasonal dates, and sale cut-off | `recalculate-seasonal-availability` | `recalculate_seasonal_availability` | Reads only |
| F2 Mark unavailable / normal price / discounted price | `mark-product-unavailable` etc. | 3 small functions | No storage (as the BPMN says) |
| F2 Save prices and availability changes | `save-seasonal-availability` | `save_seasonal_availability` | Updates product |

## LESP rules enforced by the database

| LESP | Rule | How |
|---|---|---|
| L1 | No listing without allergen confirmation | `chk_allergens` |
| L2 | Best-before or use-by date required; sale ends on or before both | `chk_has_date`, `chk_sale_bb`, `chk_sale_useby`; daily check makes past-date items unavailable |
| L3 | Organic only if verified | `chk_organic` (`organic_claim` needs `organic_verified = TRUE`) |
| L4 | Stock never below 0; no stock means not on sale | `chk_quantity`; `stockAndListingEligible` |
| E1 | Same checks for every producer; only own products can be updated | One validation path; ownership check in `validate_inventory_update` |
| E2 | Discount only if the producer said yes, 1-99 %, worked out from the normal price | `chk_discount`; `normal_price` never changes in F2 |
| S1 | Clear feedback for non-technical producers | `inventory_updates.message` holds the `validationMessage` / `saveMessage` |
| S2 | Less waste at season end | `discount_after_season`, `selling_price` |
| P1 | Certificate service down: 3 retries, then admin | `certificate_attempts` (max 3), `certificate_verified_by = 'admin'` |
| P2 | Nothing changes silently; no double updates | `audit_log`; `update_request_id` as primary key; `version` check before saving |
| P3 | Least privilege | Worker DB user has no DELETE |

## Not in this database (Task 2)

The SR model also covers orders, payment and 5 % commission, weekly settlement and delivery.
Neither F1 nor F2 uses them, so they're left out for now. Task 2 would add `orders`,
`order_items` and `settlements` tables linked to `products` and `producers`.

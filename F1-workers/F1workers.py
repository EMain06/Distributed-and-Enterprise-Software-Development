"""
Camunda job workers, using Camunda's official Python SDK (camunda-orchestration-sdk).
Docs: https://docs.camunda.io/docs/apis-tools/python-sdk/job-workers/

Run:  python workers.py

Each worker is registered in WORKERS at the bottom: the job type must match the
"Task definition > Type" set on the service task in the BPMN.

F1 Listing and Verification job types:
  organicRequest        Request organic certificate Verification -> mock certificate service
  approveListing        Approve product listing                  -> db.approve_listing
  DB-SaveListing        Save product data and publish            -> db.db_save_listing
  SendProductRejection  send certificate rejection               -> db.record_listing_outcome
  SendProductAccept     Notify Producer, Product Live            -> db.record_listing_outcome
("Validate Product Info" is a FEEL script task, so it has no worker.)
"""
import asyncio
import logging
import os
import sys
import threading
from pathlib import Path

import requests
from dotenv import load_dotenv
from camunda_orchestration_sdk import (
    CamundaAsyncClient,
    ConnectedJobContext,
    JobError,
    SyncJobContext,
    WorkerConfig,
)

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Product Database functions live in ../database/db.py (one function per job type)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "database"))
import db  # noqa: E402

VERIFY_URL = os.getenv("ORGANIC_VERIFY_URL", "http://localhost:5001/verify")
VERIFY_TIMEOUT = float(os.getenv("ORGANIC_VERIFY_TIMEOUT", "5"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("workers")


def call_verification_service(reference: str) -> dict:  # calls the external verification service to verify the organic certificate reference number
    try:
        resp = requests.post(VERIFY_URL, json={"referenceNumber": reference}, timeout=VERIFY_TIMEOUT)
    except requests.RequestException:
        # connection refused or timed out = service unavailable -> BPMN error, caught by the boundary event
        raise JobError(error_code="SERVICE_UNAVAILABLE", message="Verification service unreachable") from None
    if resp.status_code >= 500:
        raise JobError(error_code="SERVICE_UNAVAILABLE", message=f"Verification service returned {resp.status_code}")
    resp.raise_for_status()  # other 4xx = bug on our side -> job fails -> incident in Operate
    return resp.json()


# ------------------------------------------------------------------
# Python Workers
# A handler gets the job, reads its variables, and returns a dict.
# Returning the dict completes the job and those values become process variables.

async def organic_request(job: ConnectedJobContext) -> dict:  # Organic Certificate Verification (organicRequest)
    variables = job.variables.to_dict()
    reference = (variables.get("organicCertificateReference") or "").strip()
    if not reference:
        job.log.info("organicRequest: no reference number -> Verified=False")
        return {"Verified": False, "verificationReason": "No organic reference number provided"}

    try:
        result = await asyncio.to_thread(call_verification_service, reference)
    except JobError:
        job.log.warning(f"organicRequest: {reference} -> SERVICE_UNAVAILABLE")
        raise

    verified = bool(result.get("verified"))
    job.log.info(f"organicRequest: {reference} -> Verified={verified} ({result.get('reason')})")
    return {"Verified": verified, "verificationReason": result.get("reason")}


# The handlers below call the Product Database (database/db.py). They are plain (non-async)
# functions, so the SDK runs them in a worker thread. If one raises (e.g. the database is
# down), the job fails, Camunda retries it, and after the last retry it shows as an incident.

def approve_listing(job: SyncJobContext) -> dict:  # Approve product listing (approveListing)
    variables = job.variables.to_dict()
    result = db.approve_listing(variables)
    if result["approval"]:
        job.log.info(f"approveListing: '{variables.get('productName')}' -> approved")
    else:
        job.log.info(f"approveListing: '{variables.get('productName')}' -> rejected ({result['approvalReason']})")
    return result


def save_listing(job: SyncJobContext) -> dict:  # Save product data and publish (DB-SaveListing)
    variables = job.variables.to_dict()
    result = db.db_save_listing(variables, key=int(job.process_instance_key))
    job.log.info(f"DB-SaveListing: saved '{variables.get('productName')}' as product {result['productId']}")
    return result


def send_product_rejection(job: SyncJobContext) -> dict:  # send certificate rejection (SendProductRejection)
    result = db.record_listing_outcome(job.variables.to_dict(), "rejected", key=int(job.process_instance_key))
    job.log.info(f"NOTIFY PRODUCER: {result['producerMessage']}")
    return result


def send_product_accept(job: SyncJobContext) -> dict:  # Notify Producer, Product Live (SendProductAccept)
    result = db.record_listing_outcome(job.variables.to_dict(), "live", key=int(job.process_instance_key))
    job.log.info(f"NOTIFY PRODUCER: {result['producerMessage']}")
    return result


# Variables db_save_listing needs from the F1 process (form fields + results of earlier tasks)
LISTING_VARIABLES = [
    "producerId", "productName", "category", "price", "quantity",
    "bestBeforeDate", "useByDate", "isSeasonal", "saleEndDate", "availabilityStart", "availabilityEnd",
    "allergenInformationConfirmed", "organicClaim", "Verified", "Retried", "approval", "certificateDecision"
]
NOTICE_VARIABLES = ["producerId", "productId", "productName", "verificationReason", "approvalReason"]

# job type in the BPMN -> (handler, variables the handler needs; None = all)
WORKERS = {
    # F1: Listing and Verification
    "organicRequest": (organic_request, ["organicCertificateReference"]),
    "approveListing": (approve_listing, ["producerId", "productName"]),
    "DB-SaveListing": (save_listing, LISTING_VARIABLES),
    "SendProductRejection": (send_product_rejection, NOTICE_VARIABLES),
    "SendProductAccept": (send_product_accept, NOTICE_VARIABLES),
}

# ------------------------------------------------------------------


def start_mock_service():
    from mock_certificate import app
    port = int(os.getenv("MOCK_SERVICE_PORT", "5001"))
    threading.Thread(
        target=lambda: app.run(port=port, use_reloader=False), daemon=True, name="mock-verification"
    ).start()
    log.info("Mock verification service running on http://localhost:%s", port)


def camunda_settings() -> dict:
    """Connection settings for the SDK. It reads CAMUNDA_* variables from .env by itself;
    this also accepts the older ZEEBE_* names so an existing .env keeps working."""
    settings = {}
    client_id = os.getenv("CAMUNDA_CLIENT_ID") or os.getenv("ZEEBE_CLIENT_ID")
    client_secret = os.getenv("CAMUNDA_CLIENT_SECRET") or os.getenv("ZEEBE_CLIENT_SECRET")
    rest_address = os.getenv("CAMUNDA_REST_ADDRESS") or os.getenv("ZEEBE_REST_ADDRESS")
    if not rest_address and os.getenv("ZEEBE_CLUSTER_ID") and os.getenv("ZEEBE_REGION"):
        rest_address = f"https://{os.environ['ZEEBE_REGION']}.zeebe.camunda.io/{os.environ['ZEEBE_CLUSTER_ID']}"
    if client_id:
        settings["CAMUNDA_CLIENT_ID"] = client_id
    if client_secret:
        settings["CAMUNDA_CLIENT_SECRET"] = client_secret
    if rest_address:
        settings["CAMUNDA_REST_ADDRESS"] = rest_address
    return settings


async def main():  # main function to start the workers
    if os.getenv("MOCK_SERVICE", "false").lower() == "true":
        start_mock_service()

    async with CamundaAsyncClient(configuration=camunda_settings(), logger=log) as client:
        for job_type, (handler, fetch_variables) in WORKERS.items():
            client.create_job_worker(
                config=WorkerConfig(
                    job_type=job_type,
                    job_timeout_milliseconds=30_000,  # how long a worker has before the job is handed to another
                    fetch_variables=fetch_variables,
                ),
                callback=handler,
            )
        log.info("Workers ready: %s", ", ".join(WORKERS))
        await client.run_workers()  # keeps polling for jobs until stopped (Ctrl+C)


if __name__ == "__main__":
    asyncio.run(main())
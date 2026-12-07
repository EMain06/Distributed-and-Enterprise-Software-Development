import asyncio
import os
import logging
import threading
from pathlib import Path

import requests
from dotenv import load_dotenv
from pyzeebe import ZeebeTaskRouter, ZeebeWorker, create_camunda_cloud_channel
from pyzeebe.errors import BusinessError

load_dotenv(Path(__file__).with_name('.env'))

router = ZeebeTaskRouter()

VERIFY_URL = os.getenv("ORGANIC_VERIFY_URL", "http://localhost:5001/verify")
VERIFY_TIMEOUT = float(os.getenv("ORGANIC_VERIFY_TIMEOUT", "5"))


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("workers")


def call_verification_service(reference: str) -> dict:
    try:
        resp = requests.post(VERIFY_URL, json={"referenceNumber": reference}, timeout=VERIFY_TIMEOUT)
    except requests.RequestException:
        # connection refused or timed out = service unavailable
        raise BusinessError("SERVICE_UNAVAILABLE", "Verification service unreachable") from None
    if resp.status_code >= 500:
        raise BusinessError("SERVICE_UNAVAILABLE", f"Verification service returned {resp.status_code}")
    resp.raise_for_status()  # other 4xx = bug on our side -> job fails -> incident in Operate
    return resp.json()


@router.task(task_type="organicRequest")
async def organic_request(organicCertificateReference: str = None):
    reference = (organicCertificateReference or "").strip()
    if not reference:
        log.info("organicRequest: no reference number -> Verified=False")
        return {"Verified": False, "verificationReason": "No organic reference number provided"}

    try:
        result = await asyncio.to_thread(call_verification_service, reference)
    except BusinessError:
        log.warning("organicRequest: %s -> SERVICE_UNAVAILABLE", reference)
        raise

    verified = bool(result.get("verified"))
    log.info("organicRequest: %s -> Verified=%s (%s)", reference, verified, result.get("reason"))
    return {"Verified": verified, "verificationReason": result.get("reason")}






def start_mock_service():
    from mock_certificate import app
    port = int(os.getenv("MOCK_SERVICE_PORT", "5001"))
    threading.Thread(
        target=lambda: app.run(port=port, use_reloader=False), daemon=True, name="mock-verification"
    ).start()
    log.info("Mock verification service running on http://localhost:%s", port)

async def main():
    channel = create_camunda_cloud_channel(
        client_id=os.environ["ZEEBE_CLIENT_ID"],
        client_secret=os.environ["ZEEBE_CLIENT_SECRET"],
        cluster_id=os.environ["ZEEBE_CLUSTER_ID"],
        region=os.environ["ZEEBE_REGION"],
    )
    worker = ZeebeWorker(channel)
    worker.include_router(router)
    log.info("Workers ready: %s", ", ".join(t.config.type for t in router.tasks))

    await worker.work()


if __name__ == "__main__":
    asyncio.run(main())
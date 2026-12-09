import asyncio
import sys
from pathlib import Path

from camunda_orchestration_sdk import (
    CamundaAsyncClient,
    ConnectedJobContext,
    WorkerConfig,
)

# Allow access to the existing database folder.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from database import db


# Register a worker with the Camunda cluster.
def register_worker(client, job_type, callback):

    client.create_job_worker(
        config=WorkerConfig(
            job_type=job_type,
            job_timeout_milliseconds=30_000,
            max_concurrent_jobs=5,
            worker_name=f"desd12-{job_type}",
        ),
        callback=callback,
        execution_strategy="async",
    )


# Read products from the database.
async def load_products_for_review(
    job: ConnectedJobContext,
) -> dict[str, object]:

    variables = job.variables.to_dict()

    return await asyncio.to_thread(
        db.load_products_for_review,
        variables
    )


# Register the marketplace workers.
def register_workers(client: CamundaAsyncClient) -> None:

    register_worker(
        client,
        "load-products-for-review",
        load_products_for_review
    )
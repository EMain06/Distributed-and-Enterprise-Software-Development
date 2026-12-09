import asyncio
import sys
import uuid
from pathlib import Path

from camunda_orchestration_sdk import (
    CamundaAsyncClient,
    ConnectedJobContext,
    WorkerConfig,
    MessagePublicationRequest,
    MessagePublicationRequestVariables,
)

# Allow access to the existing database folder.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from database import db

# Validate the producer's submitted inventory update.
async def validate_inventory_update(job: ConnectedJobContext):
    variables = job.variables.to_dict()

    return await asyncio.to_thread(
        db.validate_inventory_update,
        variables
    )


# Calculate the selling price and product availability.
async def determine_product_availability(job: ConnectedJobContext):
    variables = job.variables.to_dict()

    return await asyncio.to_thread(
        db.determine_product_availability,
        variables
    )


# Save the updated inventory information.
async def save_inventory_and_availability(job: ConnectedJobContext):
    variables = job.variables.to_dict()

    return await asyncio.to_thread(
        db.save_inventory_and_availability,
        variables
    )

# Send the producer's inventory update to the marketplace.
async def send_inventory_update(job: ConnectedJobContext):

    variables = job.variables.to_dict()

    # Generate a unique identifier for each submission.
    request_id = str(job.job_key)
    
    variables["updateRequestId"] = request_id

    # Map form variables to the database variable names.
    variables["seasonStartDate"] = variables.get(
        "availabilityStart"
    )

    variables["seasonEndDate"] = variables.get(
        "availabilityEnd"
    )

    # Publish the inventory update to the marketplace.
    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="inventory_update_submitted",
            correlation_key=request_id,
            message_id=f"inventory_update:{request_id}",
            time_to_live=60_000,
            variables=MessagePublicationRequestVariables.from_dict(
                variables
            ),
        )
    )

    return {"updateRequestId": request_id}

# Send the inventory update result back to the producer.
async def send_inventory_result(job: ConnectedJobContext, outcome: str):

    variables = job.variables.to_dict()
    request_id = variables["updateRequestId"]

    # Prepare the response variables.
    response = {
        "updateRequestId": request_id,
        "updateOutcome": outcome,
        "validationMessage": variables.get("validationMessage", ""),
        "saveMessage": variables.get("saveMessage", ""),
    }

    # Publish the result to the waiting producer process.
    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="inventory_update_result",
            correlation_key=request_id,
            message_id=f"inventory_result:{request_id}",
            time_to_live=60_000,
            variables=MessagePublicationRequestVariables.from_dict(
                response
            ),
        )
    )

    return response

# Inform the producer that their submission is invalid.
async def send_inventory_validation_feedback(job: ConnectedJobContext):
    return await send_inventory_result(job, "invalid")


# Inform the producer that the database save failed.
async def send_inventory_save_failure(job: ConnectedJobContext):
    return await send_inventory_result(job, "save_failed")


# Confirm that the inventory update was successful.
async def send_inventory_update_confirmation(job: ConnectedJobContext):
    return await send_inventory_result(job, "saved")


def get_product_variables(job: ConnectedJobContext):
    variables = job.variables.to_dict()

    product = variables.get("product")

    if isinstance(product, dict):
        variables["productId"] = product["productId"]

    return variables

# Check stock, seasonal dates and sale cut-off.
async def recalculate_seasonal_availability(
    job: ConnectedJobContext
):
    variables = get_product_variables(job)

    return await asyncio.to_thread(
        db.recalculate_seasonal_availability,
        variables
    )


# Mark an ineligible product as unavailable.
async def mark_product_unavailable(
    job: ConnectedJobContext
):
    variables = get_product_variables(job)

    return await asyncio.to_thread(
        db.mark_product_unavailable,
        variables
    )


# Maintain the normal selling price and availability.
async def set_normal_price_and_availability(
    job: ConnectedJobContext
):
    variables = get_product_variables(job)

    return await asyncio.to_thread(
        db.set_normal_price_and_availability,
        variables
    )


# Apply the discount authorised by the producer.
async def apply_agreed_discounted_price(
    job: ConnectedJobContext
):
    variables = get_product_variables(job)

    return await asyncio.to_thread(
        db.apply_agreed_discounted_price,
        variables
    )


# Save the reviewed price and availability to TiDB.
async def save_seasonal_availability(
    job: ConnectedJobContext
):
    variables = get_product_variables(job)

    return await asyncio.to_thread(
        db.save_seasonal_availability,
        variables
    )

# Register an individual job worker with Camunda.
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

def register_workers(client: CamundaAsyncClient) -> None:

    register_worker(
        client,
        "load-products-for-review",
        load_products_for_review
    )

    register_worker(
        client,
        "validate-inventory-update",
        validate_inventory_update
    )

    register_worker(
        client,
        "determine-product-availability",
        determine_product_availability
    )

    register_worker(
        client,
        "save-inventory-and-availability",
        save_inventory_and_availability
    )
    register_worker(
        client,
        "send-inventory-update",
        send_inventory_update
    )
    register_worker(
        client,
        "send-inventory-validation-feedback",
        send_inventory_validation_feedback
    )

    register_worker(
        client,
        "send-inventory-save-failure",
        send_inventory_save_failure
    )

    register_worker(
        client,
        "send-inventory-update-confirmation",
        send_inventory_update_confirmation
    )

    register_worker(
        client,
        "recalculate-seasonal-availability",
        recalculate_seasonal_availability
    )

    register_worker(
        client,
        "mark-product-unavailable",
        mark_product_unavailable
    )

    register_worker(
        client,
        "set-normal-price-and-availability",
        set_normal_price_and_availability
    )

    register_worker(
        client,
        "apply-agreed-discounted-price",
        apply_agreed_discounted_price
    )

    register_worker(
        client,
        "save-seasonal-availability",
        save_seasonal_availability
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



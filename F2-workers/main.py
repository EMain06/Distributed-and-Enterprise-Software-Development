"""
Entry point for the Bristol Regional Food Network
Camunda 8 Python job workers.

Connects to the Camunda SaaS cluster and starts
the marketplace job workers.
"""

import asyncio
from config import validate_config

from camunda_orchestration_sdk import CamundaAsyncClient
from workers import register_workers


async def main() -> None:

    # Validate the environment configuration.
    validate_config()

    # Connect to the Camunda SaaS cluster.
    async with CamundaAsyncClient() as client:

        # Register the job workers.
        register_workers(client)

        print("Workers registered. Waiting for Camunda jobs...")

        # Keep the workers running to receive jobs.
        await client.run_workers()


if __name__ == "__main__":
    asyncio.run(main())
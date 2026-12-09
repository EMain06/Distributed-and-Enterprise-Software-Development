import config

from camunda_orchestration_sdk import (
    CamundaClient,
    ProcessCreationById,
)

config.validate_config()

with CamundaClient() as client:
    result = client.create_process_instance(
        data=ProcessCreationById(
            process_definition_id="Process_06vnz0a",
            process_definition_version=-1,
        )
    )

    print(result)
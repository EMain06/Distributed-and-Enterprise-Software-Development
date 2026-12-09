import config

from camunda_orchestration_sdk import (
    CamundaClient,
    ProcessCreationById,
    ProcessInstanceCreationStartInstruction,
)

config.validate_config()

with CamundaClient() as client:
    result = client.create_process_instance(
        data=ProcessCreationById(
            process_definition_id="Process_0byk59e",
            process_definition_version=-1,
            start_instructions=[
                ProcessInstanceCreationStartInstruction(
                    element_id="Activity_0227f4j"
                )
            ],
        )
    )

    print(result)
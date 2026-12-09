import config
from camunda_orchestration_sdk import CamundaClient

# Validate the environment configuration
config.validate_config()

# Test the connection to Camunda
with CamundaClient() as client:
    topology = client.get_topology()

    print("Camunda connection successful.")
    print(topology)
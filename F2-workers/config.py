import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the configuration file
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env
load_dotenv(BASE_DIR / ".env")

# Required Camunda configuration
CAMUNDA_REQUIRED = [
    "CAMUNDA_REST_ADDRESS",
    "CAMUNDA_CLIENT_ID",
    "CAMUNDA_CLIENT_SECRET",
    "CAMUNDA_AUTH_STRATEGY"
]

# Required database configuration
DATABASE_REQUIRED = [
    "TIDB_HOST",
    "TIDB_USER",
    "TIDB_PASSWORD"
]


def validate_config():
    """Check that required environment variables are configured."""

    required = CAMUNDA_REQUIRED + DATABASE_REQUIRED

    missing = [
        name for name in required
        if not os.getenv(name)
    ]

    if missing:
        raise RuntimeError(
            "Missing configuration: " + ", ".join(missing)
        )

    print("Configuration validated successfully.")


if __name__ == "__main__":
    validate_config()
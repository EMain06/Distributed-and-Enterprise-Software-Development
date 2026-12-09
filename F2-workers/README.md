# Bristol Regional Food Network – Python Workers

## Overview

This Python worker project connects the Camunda 8 operational BPMN processes to the TiDB/MySQL database. It provides shared configuration, database integration and reusable worker registration for the marketplace system.

## Project Files

- `main.py` – Starts the Camunda worker application.
- `workers.py` – Defines and registers job workers.
- `config.py` – Loads and validates environment configuration.
- `.env.example` – Template for required environment variables.
- `.gitignore` – Excludes credentials and temporary files.
- `requirements.txt` – Required Python dependencies.
- `test_connection.py` – Tests Camunda API connectivity.
- `test_process.py` – Creates a controlled F2 process instance for integration testing.
- `../database/db.py` – Existing shared database access and business logic.
- `test_producer.py` – Starts an F2 Producer process instance for integration testing.

## Setup

1. Navigate to the repository root.
2. Create and activate a Python virtual environment.
3. Install dependencies using `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` in the repository root.
5. Populate `.env` with authorised Camunda and TiDB credentials.
6. Navigate to the `F2-workers` directory.
7. Run `python config.py` to validate the configuration.
8. Run `python test_connection.py` to verify connectivity.
9. Run `python main.py` to start all 13 registered workers.

## Security

Database passwords and Camunda API secrets are stored locally in `.env`. This file must never be committed to version control.

The database connection uses TLS certificate verification.
## Integration Testing

Testing conducted on 8–9 December 2026:

| Test | Result |
|------|--------|
| Configuration validation | Passed |
| TiDB database connection | Passed |
| Camunda API connection | Passed |
| Registration of all 13 workers | Passed |
| Producer inventory update | Passed |
| Marketplace inventory processing | Passed |
| Database persistence | Passed |
| Seasonal availability review (manual trigger) | Passed |
| Invalid product rejection | Passed |
| Validation feedback and correction loop | Passed |
| Stock replenishment | Passed |
| Seasonal discount calculation | Passed |

Both core F2 workflows were successfully executed and
verified using Camunda Operate and database queries.

Automatic timer execution, expired sale date handling and
database failure recovery have not been independently verified.

Integration tests should only be executed during coordinated
testing because they may modify shared database records.

The `load-products-for-review` worker successfully completed a job from version 15 of the F2 operational BPMN.

Full F1 and F2 process execution has not been tested as part of this infrastructure implementation. Visual verification in Operate was unavailable due to the teaching environment becoming unhealthy.

The process creation test should only be executed during coordinated integration testing because subsequent activities may modify shared database records.

## References and Development Support

The worker application is adapted from the university-provided Camunda 8 BPM Automation tutorials and Class Example.

Generative AI was used to assist with configuration development, worker integration, troubleshooting and documentation.
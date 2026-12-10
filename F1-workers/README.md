# F2 – Inventory and Seasonal Availability Management

This guide runs every path through the operational BPMN model **F1 - Listing and Verification**,
using the Camunda forms, the Python workers (`F1-workers/F1workers.py`), the mock certificate
service (`F1-workers/mock_certificate.py`) and the Product Database (`database/db.py`).

This functionality allows producers to update product quantities, seasonal availability dates and discount preferences. Camunda 8 coordinates the operational business processes, while Python workers execute business logic and communicate with the TiDB/MySQL database.

The implementation consists of two executable processes:

- F2-Producer – Handles inventory submissions, update confirmation, validation feedback and failure recovery.
- F2-Marketplace – Validates inventory updates, calculates pricing and availability, saves changes and performs seasonal availability reviews.

## Project Files

- `main.py` – Starts the Camunda worker application.
- `workers.py` – Defines and registers all 13 F2 job workers.
- `config.py` – Loads and validates environment configuration.
- `test_connection.py` – Tests Camunda API connectivity.
- `test_producer.py` – Starts an F2-Producer process instance.
- `test_process.py` – Manually triggers the seasonal availability review.
- `../database/db.py` – Shared database access and business logic.
- `../.env.example` – Template for required environment variables.
- `../requirements.txt` – Required Python dependencies.
- `../.gitignore` – Excludes credentials and temporary files.

### 1.1 `.env` in the `root` folder

1. Navigate to the repository root.
2. Create and activate a Python virtual environment.
3. Install dependencies using `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` in the repository root.
5. Populate `.env` with authorised Camunda and TiDB credentials.
6. Navigate to the `F2-workers` directory.
7. Run `python config.py` to validate the configuration.
8. Run `python test_connection.py` to verify Camunda connectivity.
9. Run `python main.py` to start all 13 workers.

Keep the workers running throughout integration testing.

```
python3 -m pip install -r requirements.txt      # Windows: py -m pip install -r requirements.txt
python3 -m pip show camunda-orchestration-sdk   # must say Version: 9.1.x (10.x fails on Camunda 8.9)
python3 F1-workers/F1workers.py
```

Deploy the F2 operational BPMN and its associated forms to the Camunda cluster if they are not already deployed.

To start an inventory update, run the following from a separate terminal inside `F2-workers`:

`python test_producer.py`

Open Camunda Tasklist and complete the **Enter inventory update** task.

Process execution can be monitored through Camunda Operate.

## 3. Test Scenarios

Testing was conducted between 8 and 10 December 2026.

The following scenarios use test product `90001` (Heritage Carrots), which has a normal selling price of £2.50.

Dates should be adjusted accordingly if testing is conducted after December 2026.

### Scenario 1 – Successful inventory update

Submit the following inventory information:

| Field | Value |
|---|---|
| Product ID | 90001 |
| Quantity | 50 |
| Seasonal start | 01/12/2026 |
| Seasonal end | 23/12/2026 |
| Discount after season | Yes |
| Discount percentage | 10 |
| Last date offered for sale | 24/12/2026 |

Expected result:

- Inventory validation succeeds.
- Quantity and seasonal dates are saved.
- Selling price remains £2.50.
- The product is available.
- The producer receives confirmation.

### Scenario 2 – Invalid inventory update

Repeat scenario 1 using product ID `999999`, which does not exist in the test database.

Expected result:

- Inventory validation fails.
- The Marketplace sends validation feedback.
- The Producer returns to the inventory update form.
- No inventory changes are saved.

Correct the product ID to `90001` and resubmit to continue the process.

### Scenario 3 – Zero stock

Repeat scenario 1 with quantity set to `0`.

Expected result:

- The inventory update is saved.
- Quantity becomes 0.
- `product_available` becomes 0.
- The product is unavailable for new orders.

### Scenario 4 – Stock replenishment

Repeat scenario 1 with quantity set to `50` after completing scenario 3.

Expected result:

- Product quantity is restored.
- `product_available` becomes 1, provided the product satisfies the availability requirements.

### Scenario 5 – Seasonal discount

Submit the following inventory information:

| Field | Value |
|---|---|
| Product ID | 90001 |
| Quantity | 50 |
| Seasonal start | 01/12/2026 |
| Seasonal end | 08/12/2026 |
| Discount after season | Yes |
| Discount percentage | 10 |
| Last date offered for sale | 24/12/2026 |

Expected result:

- The seasonal end date has passed.
- A 10% discount is applied to the normal price of £2.50.
- The selling price becomes £2.25.
- The product remains available.

The discounted price and stock quantity were verified through database queries.

### Scenario 6 – Expired sale date

**Setup:**
1. Stop the workers (Ctrl+C).
2. In `.env`, set `MOCK_SERVICE=false`. The verification service is now not running, so every
   call fails as unreachable.
3. Start the workers again: `python3 F1-workers/F1workers.py`.
4. Make sure the **Retry Loop** timer is `PT10S` (see 1.1), or each retry waits 10 minutes.

| Field | Value |
|---|---|
| Product ID | 90001 |
| Quantity | 50 |
| Seasonal start | 01/12/2026 |
| Seasonal end | 05/12/2026 |
| Discount after season | Yes |
| Discount percentage | 10 |
| Last date offered for sale | 08/12/2026 |

**Steps:**
1. Complete **submit product information**.
2. Wait about 15 seconds while it retries.
3. A **Manual Verify Certificate** task appears in Tasklist. Open it, Select **Verified**.

- The product still has stock.
- The last permitted sale date has passed.
- `product_available` becomes 0.

**Worker log:**
```
organicRequest: ORG-GB-1001 -> SERVICE_UNAVAILABLE      (3 times, about 5 seconds apart)
approveListing: '<product name>' -> approved
DB-SaveListing: saved '<product name>' as product <id>
NOTIFY PRODUCER: '<product name>' is now live on the marketplace
```

With the workers running, execute:

`python test_process.py`

This manually starts the seasonal availability review.

Expected result:

As scenario 6 (with `MOCK_SERVICE=false`), but on **Manual Verify Certificate** Select **Reject** on the form.

The review was executed successfully and database record versions were checked to verify persistence.

The expired product was also reviewed and remained unavailable.

### Scenario 8 – Simulated database save failure and cancellation

A temporary failure condition was introduced into the inventory save worker for test product `90001`.

The worker returned `updateSaved = false` without saving the inventory update.

Steps:

1. Submit a valid inventory update.
2. Observe the Marketplace following the save-failure branch.
3. Open **Review save failure and choose action** in Tasklist.
4. Select Cancel.

Expected result:

- The Marketplace sends save-failure feedback.
- The Producer follows the cancellation branch.
- The process ends at Inventory update cancelled.

### Scenario 9 – Simulated database save failure and retry

Repeat scenario 8, but select Retry instead of Cancel.

Expected result:

- The Producer follows the retry branch.
- The inventory update form becomes available again.
- The producer can resubmit the inventory information.

The failure simulation is temporary testing code and must not be included in the submitted implementation.

These scenarios test BPMN failure routing rather than an actual database outage.

## 4. Database Verification

The following command can be executed from inside `F2-workers` to inspect the test product:

```bash
python -c "import config; from workers import db; exec('with db.tx() as cur:\n cur.execute(\"SELECT product_id, quantity, selling_price, product_available, version FROM products WHERE product_id=90001\")\n print(cur.fetchone())')"
```

Database output can be compared against the expected results for each scenario.

## 5. Integration Testing Results

| Test | Result |
|---|---|
| Configuration validation | Passed |
| TiDB database connection | Passed |
| Camunda API connection | Passed |
| Registration of all 13 workers | Passed |
| Producer inventory update | Passed |
| Marketplace inventory processing | Passed |
| Database persistence | Passed |
| Invalid product rejection | Passed |
| Validation feedback and correction loop | Passed |
| Zero-stock handling | Passed |
| Stock replenishment | Passed |
| Seasonal discount calculation | Passed |
| Expired sale date handling | Passed |
| Seasonal availability review | Passed – manually triggered |
| Save failure and cancellation | Passed – simulated |
| Save failure and retry routing | Passed – simulated |
| Automatic 24-hour timer execution | Not independently tested |

Execution paths were inspected using Camunda Operate, with database queries used to verify inventory quantities, selling prices and availability.

## 6. Security

- Database passwords and Camunda API credentials are stored locally in `.env`.
- The `.env` file must never be committed to version control.
- Database connections use TLS certificate verification.
- Integration testing should be coordinated because workers may modify shared database records.

## 7. Known Limitations

- The seasonal review was manually triggered during testing. Automatic 24-hour timer execution was not independently verified.
- Database save-failure handling was tested through controlled simulation rather than an actual database outage.
- Producer identity and ownership verification require further integration with authenticated user accounts.

## 8. References and Development Support

The worker application is adapted from the university-provided Camunda 8 BPM Automation tutorials and Class Example.

Generative AI was used to assist with configuration development, Python worker implementation, integration, troubleshooting, testing and documentation.
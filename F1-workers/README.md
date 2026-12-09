# F1 Listing and Verification: How to Run Every Scenario

This guide runs every path through the operational BPMN model **F1 - Listing and Verification**,
using the Camunda forms, the Python workers (`Camunda/F1workers.py`), the mock certificate
service (`Camunda/mock_certificate.py`) and the Product Database (`database/db.py`).

| # | Scenario | Ends at |
|---|---|---|
| 1 | Non-organic product goes live | Notify Producer, Product Live |
| 2 | Seasonal product goes live | Notify Producer, Product Live |
| 3 | Invalid details, producer corrects them, product goes live | Notify Producer, Product Live |
| 4 | Organic product, certificate valid | Notify Producer, Product Live |
| 5 | Organic product, certificate invalid (expired, suspended or unknown) | Product Rejected |
| 6 | Verification service down, retried 3 times, admin approves | Notify Producer, Product Live |
| 7 | Verification service down, retried 3 times, admin rejects | Product Rejected |
| 8 | Duplicate listing refused at approval | Product Rejected |
| 9 | Database unavailable (technical failure) | Incident, then continues after retry |

Dates in this guide assume the demo runs on **10 December 2026**. If you run it later, move the
best-before, use-by and sale end dates so they are still in the future.

---

## 1. One-time setup


### 1.1 `.env` in the `Camunda` folder

```
CAMUNDA_CLIENT_ID=...
CAMUNDA_CLIENT_SECRET=...
CAMUNDA_REST_ADDRESS=https://lhr-1.api.camunda.io/<cluster-id>

MOCK_SERVICE=true
ORGANIC_VERIFY_URL=http://localhost:5001/verify

TIDB_HOST=...
TIDB_PORT=4000
TIDB_USER=...
TIDB_PASSWORD=...
TIDB_DB_NAME=food_network
```

### 1.2 Install and start the workers

```
python3 -m pip install -r requirements.txt      # Windows: py -m pip install -r requirements.txt
python3 -m pip show camunda-orchestration-sdk   # must say Version: 9.1.x (10.x fails on Camunda 8.9)
python3 Camunda/F1workers.py
```

The terminal should show:

```
INFO Mock verification service running on http://localhost:5001
INFO Workers ready: organicRequest, approveListing, DB-SaveListing, SendProductRejection, SendProductAccept
```

Leave it running. Every log line quoted below appears in this terminal (after the SDK's
`[sdk=... job_type=...]` prefix).

### 1.3 Starting an instance

1. In Camunda Hub open **F1 - Listing and Verification** and choose **Deploy & Run** (or **Run**).
2. Either leave **Variables** empty and fill the form by hand, or paste a scenario's JSON from this
   guide. Pasted values pre-fill the form because the keys match the form fields.
3. Open **Tasklist**, claim **submit product information**, check the values and click
   **Submit for validation**.
4. Follow the instance in **Operate**. The *Process Instance Key* shown there is stored in the
   `process_instance_key` column of `products` and `audit_log`, so you can match the two.

### 1.4 Mock certificate references

| Reference | Mock service result |
|---|---|
| `ORG-GB-1001` | valid (expires 2027-06-30) |
| `ORG-GB-1002` | valid (expires 2027-07-12) |
| `ORG-GB-2001` | invalid: Certificate Expired |
| `ORG-GB-3001` | invalid: Certificate suspended |
| `ORG-GB-9999` (any other) | invalid: Certificate Not Found |

### 1.5 Product names must be new each run

**Approve product listing** refuses a second listing with the same name from the same producer
(that is scenario 8). For every other scenario, use a product name you haven't used before,
e.g. add a number: `Heritage Carrots 2`.

### 1.6 Database checks

Run these in the TiDB SQL editor after each scenario:

```sql
SELECT product_id, process_instance_key, product_name, is_seasonal, season_start_date,
       season_end_date, sale_end_date, organic_claim, organic_verified,
       certificate_verified_by, certificate_attempts
FROM food_network.products ORDER BY product_id DESC LIMIT 5;

SELECT audit_id, product_id, action, actor, process_instance_key, detail
FROM food_network.audit_log ORDER BY audit_id DESC LIMIT 5;
```

---

## 2. Scenarios

### Scenario 1: Non-organic product goes live

**Shows:** the happy path, automatic validation, approval and saving to the Product Database.

```json
{
  "productName": "Heritage Carrots",
  "category": "Vegetables",
  "productDescription": "Mixed purple, orange and yellow heritage carrots, unwashed.",
  "price": 2.5,
  "quantity": 40,
  "farmOrigin": "Hillside Farm, Chew Magna",
  "sellingUnit": "kg",
  "isSeasonal": "no",
  "harvestDate": "2026-12-07",
  "bestBeforeDate": "2026-12-24",
  "allergenInformation": [],
  "mayContainAllergens": [],
  "allergenInformationConfirmed": true,
  "organicClaim": false
}
```

**Steps:** start an instance with the JSON above, then complete **submit product information**.

**Expected path:** Validate Product Info → Valid Product Information = yes → Marked as organic = No
→ Approve product listing → Listing Approved? = Yes → Save product data and publish →
Notify Producer, Product Live.

**Worker log:**
```
approveListing: 'Heritage Carrots' -> approved
DB-SaveListing: saved 'Heritage Carrots' as product <id>
NOTIFY PRODUCER: 'Heritage Carrots' is now live on the marketplace
```

**Check:**
- Operate: instance **Completed**; variables include `validation.isValid = true`, `approval = true`, `productId`.
- `products`: new row, `organic_claim = 0`, `is_seasonal = 0`.
- `audit_log`: `LISTING_SAVED`, then `PRODUCER_NOTIFIED_LIVE`.

---

### Scenario 2: Seasonal product goes live

**Shows:** the seasonal fields being validated and the season dates being saved for F2 to use.

```json
{
  "productName": "Victoria Plums",
  "category": "Fruit",
  "productDescription": "Sweet Victoria plums, picked ripe.",
  "price": 3.2,
  "quantity": 25,
  "farmOrigin": "Orchard End, Thornbury",
  "sellingUnit": "kg",
  "isSeasonal": "yes",
  "availabilityStart": "2026-12-01",
  "availabilityEnd": "2026-12-20",
  "harvestDate": "2026-12-06",
  "bestBeforeDate": "2026-12-22",
  "saleEndDate": "2026-12-20",
  "allergenInformation": [],
  "mayContainAllergens": [],
  "allergenInformationConfirmed": true,
  "organicClaim": false
}
```

**Expected path and log:** the same as scenario 1, with this product's name.

**Check:** the new `products` row has `is_seasonal = 1`, `season_start_date = 2026-12-01`,
`season_end_date = 2026-12-20` and `sale_end_date = 2026-12-20`.

---

### Scenario 3: Invalid details, corrected by the producer

**Shows:** the automatic validation, the loop back to the producer, and the resubmit form showing
only the fields that need fixing.

The form already blocks empty required fields, so use problems the form allows but
**Validate Product Info** catches. Run any of these:

| Case | Change from scenario 1 | Field flagged |
|---|---|---|
| 3a | Leave **Best-before date** and **Use-by date** both empty | `bestBeforeDate` |
| 3b | Set **Last date offered for sale** to `2026-12-30` (after best-before `2026-12-24`) | `saleEndDate` |
| 3c | Seasonal = **Yes** with season dates, but leave **Last date offered for sale** empty | `saleEndDate` |

**Example (3b):**
```json
{
  "productName": "Kale Bunches",
  "category": "Vegetables",
  "productDescription": "Curly kale, cut this morning.",
  "price": 1.8,
  "quantity": 30,
  "farmOrigin": "Hillside Farm, Chew Magna",
  "sellingUnit": "bunch",
  "isSeasonal": "no",
  "bestBeforeDate": "2026-12-24",
  "saleEndDate": "2026-12-30",
  "allergenInformation": [],
  "mayContainAllergens": [],
  "allergenInformationConfirmed": true,
  "organicClaim": false
}
```

**Steps:**
1. Complete **submit product information**.
2. A new task, **Resubmit Flagged information**, appears in Tasklist. Open it: only the flagged
   field is shown (here, **Last date offered for sale**).
3. Correct it (e.g. `2026-12-20`) and submit.

**Expected path:** Validate Product Info → Valid Product Information = no → Resubmit Flagged
information → Validate Product Info → yes → then as scenario 1.

**Check:**
- Operate: **Validate Product Info** ran twice. After the first run, `validation.flags`
  contained `"saleEndDate"`; after the second, `validation.isValid = true`.
- The worker log only shows lines from approval onwards. Validation is a FEEL script task,
  run by Camunda itself, so it has no worker.

---

### Scenario 4: Organic product, certificate valid

**Shows:** the call to the external verification service, and the product going live as organic.

```json
{
  "productName": "Organic Free-Range Eggs",
  "category": "Eggs",
  "productDescription": "Half a dozen organic free-range eggs.",
  "price": 3.2,
  "quantity": 25,
  "farmOrigin": "Meadow Lane Farm, Thornbury",
  "sellingUnit": "box",
  "isSeasonal": "no",
  "harvestDate": "2026-12-08",
  "bestBeforeDate": "2026-12-28",
  "allergenInformation": ["eggs"],
  "mayContainAllergens": [],
  "allergenInformationConfirmed": true,
  "organicClaim": true,
  "organicCertificateReference": "ORG-GB-1001"
}
```

**Expected path:** … → Marked as organic = Yes → Request organic certificate Verification →
is certificate valid? = yes → Approve product listing → Save product data and publish →
Notify Producer, Product Live.

**Worker log:**
```
organicRequest: ORG-GB-1001 -> Verified=True (None)
approveListing: 'Organic Free-Range Eggs' -> approved
DB-SaveListing: saved 'Organic Free-Range Eggs' as product <id>
NOTIFY PRODUCER: 'Organic Free-Range Eggs' is now live on the marketplace
```

**Check:** the `products` row has `organic_claim = 1`, `organic_verified = 1`,
`certificate_verified_by = 'service'` and `certificate_attempts = 0`.

---

### Scenario 5: Organic product, certificate invalid

**Shows:** a failed verification. The producer is told why, and the product isn't published.

Use scenario 4's JSON with a new product name and one of these references:

| Case | `organicCertificateReference` | Reason given to the producer |
|---|---|---|
| 5a | `ORG-GB-2001` | Certificate Expired |
| 5b | `ORG-GB-3001` | Certificate suspended |
| 5c | `ORG-GB-9999` | Certificate Not Found |

**Expected path:** … → Request organic certificate Verification → is certificate valid? = no →
send certificate rejection → Product Rejected.

**Worker log (5a):**
```
organicRequest: ORG-GB-2001 -> Verified=False (Certificate Expired)
NOTIFY PRODUCER: '<product name>' was not published: Certificate Expired
```

**Check:**
- No new `products` row.
- `audit_log`: `LISTING_REJECTED`, with the reason in `detail`.

---

### Scenario 6: Service unavailable, retried, admin approves

**Shows:** the error path. The boundary event catches the outage, the process retries 3 times on
a timer, then hands over to an administrator.

**Setup:**
1. Stop the workers (Ctrl+C).
2. In `.env`, set `MOCK_SERVICE=false`. The verification service is now not running, so every
   call fails as unreachable.
3. Start the workers again: `python3 Camunda/F1workers.py`.
4. Make sure the **Retry Loop** timer is `PT10S` (see 1.1), or each retry waits 10 minutes.

**Input:** scenario 4's JSON with a new product name (the reference can be `ORG-GB-1001`).

**Steps:**
1. Complete **submit product information**.
2. Wait about 30 seconds while it retries.
3. A **Manual Verify Certificate** task appears in Tasklist. Open it, tick **Verified**, and submit.

**Expected path:** … → Request organic certificate Verification → Service Unavailable (error) →
Retried > 3 Times = Yes → Retry Loop → Request organic certificate Verification (3 calls in total) →
Retried > 3 Times = No →
Manual Verify Certificate → is certificate valid? = yes → Approve product listing → Save product data
and publish → Notify Producer, Product Live.

**Worker log:**
```
organicRequest: ORG-GB-1001 -> SERVICE_UNAVAILABLE      (3 times, about 10 seconds apart)
approveListing: '<product name>' -> approved
DB-SaveListing: saved '<product name>' as product <id>
NOTIFY PRODUCER: '<product name>' is now live on the marketplace
```

**Check:**
- Operate: **Service Unavailable** was triggered 3 times and **Retry Loop** ran twice (three calls,
  with a wait between each); `Retried = 3`.
- `products`: `organic_verified = 1`, `certificate_verified_by = 'admin'`, `certificate_attempts = 3`.

**Afterwards:** set `MOCK_SERVICE=true` again and restart the workers.

---

### Scenario 7: Service unavailable, admin rejects

As scenario 6 (with `MOCK_SERVICE=false`), but on **Manual Verify Certificate** leave **Verified**
unticked before submitting.

**Expected path:** … → Manual Verify Certificate → is certificate valid? = no →
send certificate rejection → Product Rejected.

**Worker log:**
```
organicRequest: ORG-GB-1001 -> SERVICE_UNAVAILABLE      (3 times)
NOTIFY PRODUCER: '<product name>' was not published: Organic certificate could not be verified
```

**Check:** no new `products` row; `audit_log` has `LISTING_REJECTED`.

**Afterwards:** set `MOCK_SERVICE=true` again and restart the workers.

---

### Scenario 8: Duplicate listing refused

**Shows:** the **Listing Approved? = No** branch. A producer can't have two approved listings with
the same name.

**Steps:** run scenario 1 again with exactly the same `productName` as an earlier product that
went live (e.g. `Heritage Carrots`). Upper or lower case doesn't matter.

**Expected path:** … → Approve product listing → Listing Approved? = No →
send certificate rejection → Product Rejected.

**Worker log:**
```
approveListing: 'Heritage Carrots' -> rejected (You already have a listing called 'Heritage Carrots' (product <id>))
NOTIFY PRODUCER: 'Heritage Carrots' was not published: You already have a listing called 'Heritage Carrots' (product <id>)
```

**Check:** no new `products` row; `audit_log` has `LISTING_REJECTED`.

---

### Scenario 9: Database unavailable (optional)

**Shows:** technical failures are retried and then raised as an incident, rather than lost.

**Setup:** stop the workers, set a wrong `TIDB_PASSWORD` in `.env`, and start the workers again.

**Steps:**
1. Run scenario 1 with a new product name.
2. The log shows **Approve product listing** failing. After 3 attempts, Operate shows an
   **incident** on that task, with the database error message.
3. Put the correct password back and restart the workers.
4. In Operate, open the incident and click **Retry**. The instance continues and the product goes
   live, as in scenario 1.

**Check:** nothing half-saved. Each database write runs in a transaction, so a failed save leaves
no partial `products` or `audit_log` rows.

---

## 3. Coverage: which scenarios exercise which parts of the model

| BPMN element | Scenarios |
|---|---|
| submit product information (user task, form) | all |
| Validate Product Info (FEEL script task) | all |
| Valid Product Information = no → Resubmit Flagged information | 3 |
| Marked as organic = No | 1, 2, 3, 8 |
| Marked as organic = Yes → Request organic certificate Verification | 4, 5, 6, 7 |
| Service Unavailable (error boundary event) + Retry Loop (timer) | 6, 7 |
| Retried > 3 Times = No → Manual Verify Certificate (admin) | 6, 7 |
| is certificate valid? = yes | 4, 6 |
| is certificate valid? = no | 5, 7 |
| Approve product listing → Listing Approved? = Yes | 1, 2, 3, 4, 6 |
| Listing Approved? = No | 8 |
| Save product data and publish (Product Database) | 1, 2, 3, 4, 6 |
| Notify Producer, Product Live (message end event) | 1, 2, 3, 4, 6 |
| send certificate rejection → Product Rejected | 5, 7, 8 |
| Incident and retry from Operate | 9 |

## 4. Troubleshooting

| Symptom | Likely cause |
|---|---|
| Instance waits on a service task, no incident | Workers not running, or the task type in the model doesn't match the worker (case-sensitive) |
| `HTTP 404` in the worker log | Wrong `CAMUNDA_REST_ADDRESS`: must be `https://<region>.api.camunda.io/<cluster-id>` |
| `missing required field 'physicalTenantId'` | SDK 10.x installed: run `python3 -m pip install "camunda-orchestration-sdk>=9.1,<10"` |
| Organic product skips verification | **Marked as organic** No arrow uses `OrganicClaim` (capital O) |
| Incident "error was not caught" on verification | Boundary event error code isn't exactly `SERVICE_UNAVAILABLE` |
| Incident on **is certificate valid?** after the admin task | Admin form has no `Verified` field |
| `organicRequest: no reference number` | Form key for the reference isn't `organicCertificateReference` |
| Every product rejected as a duplicate | Product name already used; pick a new one (see 1.6) |

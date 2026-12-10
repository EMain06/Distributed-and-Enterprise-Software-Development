-- Bristol Regional Food Network: "Product Database" / "Product records"
-- The data store both BPMNs write to:
--   F1 Listing and Verification            -> job type DB-SaveListing
--   F2 Inventory and Seasonal Availability -> job types save-inventory-and-availability,
--                                             load-products-for-review, save-seasonal-availability
-- Column names mirror the Camunda process variables (productName -> product_name, etc.).
-- Camunda 8 keeps process state. This DB keeps only business data. See DB_DESIGN.md.

-- Optional: TiDB ignores CHECK constraints unless this is ON. If you have permission,
-- run it on its own first. If not, skip it: db.py enforces the same rules.
-- SET GLOBAL tidb_enable_check_constraint = ON;

DROP DATABASE IF EXISTS food_network;
CREATE DATABASE food_network;
USE food_network;

-- i* actor: Producer. Only what F2 needs for the "producer ownership" check (data minimisation).
CREATE TABLE food_network.producers (
  producer_id    BIGINT PRIMARY KEY AUTO_INCREMENT,
  business_name  VARCHAR(120) NOT NULL,
  contact_email  VARCHAR(160) NOT NULL UNIQUE,
  created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- i* resource: "Product listing and availability". One row per approved F1 listing,
-- updated by F2. F1 only saves after "Listing Approved?" = yes, so every row passed validation.
CREATE TABLE food_network.products (
  product_id                      BIGINT PRIMARY KEY AUTO_INCREMENT,
  producer_id                     BIGINT NOT NULL,
  process_instance_key            BIGINT,              -- F1 Camunda instance that created it

  -- F1 ProductListing form (checked by "Validate Product Info")
  product_name                    VARCHAR(120) NOT NULL,
  category                        VARCHAR(40)  NOT NULL,
  normal_price                    DECIMAL(10,2) NOT NULL,   -- price; read-only in F2
  quantity                        INT NOT NULL DEFAULT 0,
  best_before_date                DATE,
  use_by_date                     DATE,
  is_seasonal                     BOOLEAN NOT NULL DEFAULT FALSE,
  sale_end_date                   DATE,
  allergen_information_confirmed  BOOLEAN NOT NULL,
  organic_claim                   BOOLEAN NOT NULL DEFAULT FALSE,

  -- F1 certificate path (organicRequest, Service Unavailable, Manual Verify Certificate)
  organic_verified                BOOLEAN,              -- Verified
  certificate_verified_by         ENUM('service','admin'),
  certificate_attempts            TINYINT NOT NULL DEFAULT 0,  -- Retried
  listing_approved                BOOLEAN NOT NULL DEFAULT TRUE,   -- approval

  -- F2 seasonal and pricing fields
  season_start_date               DATE,
  season_end_date                 DATE,
  discount_after_season           ENUM('yes','no') NOT NULL DEFAULT 'no',
  discount_percentage             TINYINT,
  selling_price                   DECIMAL(10,2),        -- normal or discounted
  product_available               BOOLEAN NOT NULL DEFAULT TRUE,

  version                         INT NOT NULL DEFAULT 0, -- F2 "if the record changed, reload"
  created_at                      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at                      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

  CONSTRAINT fk_product_producer FOREIGN KEY (producer_id) REFERENCES food_network.producers(producer_id),

  -- LESP L1: no listing without allergen confirmation
  CONSTRAINT chk_allergens   CHECK (allergen_information_confirmed = TRUE),
  -- LESP L2: a date is required, and sale must end on or before it
  CONSTRAINT chk_has_date    CHECK (best_before_date IS NOT NULL OR use_by_date IS NOT NULL),
  CONSTRAINT chk_sale_bb     CHECK (sale_end_date IS NULL OR best_before_date IS NULL OR sale_end_date <= best_before_date),
  CONSTRAINT chk_sale_useby  CHECK (sale_end_date IS NULL OR use_by_date IS NULL OR sale_end_date <= use_by_date),
  CONSTRAINT chk_seasonal    CHECK (is_seasonal = FALSE OR sale_end_date IS NOT NULL),
  -- LESP L3: organic claims only stored once verified
  CONSTRAINT chk_organic     CHECK (organic_claim = FALSE OR organic_verified = TRUE),
  -- LESP L4: stock can't be negative
  CONSTRAINT chk_quantity    CHECK (quantity >= 0),
  CONSTRAINT chk_prices      CHECK (normal_price > 0 AND (selling_price IS NULL OR selling_price > 0)),
  CONSTRAINT chk_season      CHECK (season_start_date IS NULL OR season_end_date IS NULL OR season_end_date >= season_start_date),
  -- LESP E2: discount only with a yes, and only 1-99 %
  CONSTRAINT chk_discount    CHECK ((discount_after_season = 'no' AND discount_percentage IS NULL)
                                 OR (discount_after_season = 'yes' AND discount_percentage BETWEEN 1 AND 99)),
  CONSTRAINT chk_attempts    CHECK (certificate_attempts BETWEEN 0 AND 3),

  INDEX idx_producer (producer_id),
  INDEX idx_available (product_available)
);

-- F2 producer side: one row per "inventory_update_submitted" message.
-- update_request_id is the BPMN correlation key, so a re-sent message can't be applied twice.
CREATE TABLE food_network.inventory_updates (
  update_request_id   VARCHAR(64) PRIMARY KEY,         -- updateRequestId
  product_id          BIGINT NOT NULL,
  producer_id         BIGINT NOT NULL,
  submitted           JSON NOT NULL,                   -- the update fields as sent
  update_outcome      ENUM('saved','invalid','save_failed'),  -- updateOutcome
  message             VARCHAR(500),                    -- validationMessage or saveMessage
  save_action         ENUM('retry','cancel'),          -- saveAction after a failure
  created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_upd_product FOREIGN KEY (product_id) REFERENCES food_network.products(product_id)
);

-- i* SR task "Record Audit Trail" -> softgoal "Transparent audit trail" (LESP P2).
CREATE TABLE food_network.audit_log (
  audit_id             BIGINT PRIMARY KEY AUTO_INCREMENT,
  product_id           BIGINT,
  action               VARCHAR(40) NOT NULL,  -- LISTING_SAVED, INVENTORY_SAVED, MARKED_UNAVAILABLE...
  actor                VARCHAR(80) NOT NULL,  -- 'producer:<id>' or 'worker:<job type>'
  process_instance_key BIGINT,
  detail               JSON,
  created_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_product (product_id)
);

-- Demo producer so F1 has an owner to save against
INSERT INTO food_network.producers (producer_id, business_name, contact_email)
VALUES (1, 'Demo Farm', 'demo.farm@example.com');

-- Least-privilege worker account (no DELETE, so history can't be wiped). Swap in your prefix.
-- CREATE USER '3BYa4oizpczgKhP.worker'@'%' IDENTIFIED BY 'change-me';
-- GRANT SELECT, INSERT, UPDATE ON food_network.* TO '3BYa4oizpczgKhP.worker'@'%';

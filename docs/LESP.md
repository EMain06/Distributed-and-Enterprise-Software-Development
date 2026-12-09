# LESP Evaluation: Bristol Regional Food Network

Legal, Ethical, Social and Professional issues across our two functionalities:
F1 Listing and Verification, and F2 Inventory and Seasonal Availability Management.
Each row links back to an element in our i* SR model, the BPMN step that handles it,
and the evidence in our implementation (database in `database/`).

## Traceability table

| # | Type | Issue | i* SR element | Where it is handled (BPMN) | Evidence in implementation |
|---|------|-------|---------------|----------------------------|----------------------------|
| L1 | Legal | Customers must get allergen information before buying food online | Customer softgoal: Accurate product information | F1 `Validate Product Info` flags the listing if allergen information is not confirmed, and the producer must resubmit | `products.chk_allergens`: the database refuses a product without allergen confirmation |
| L2 | Legal | Food must not be sold past its date | Customer softgoal: Accurate product information | F1 validation requires a best-before or use-by date and rejects a sale end date after best-before. F2 `Past permitted sale date?` marks the product unavailable | `chk_has_date`, `chk_sale_bb`, `chk_sale_useby`; `recalculate_seasonal_availability` sets `saleCutoffPassed` |
| L3 | Legal | "Organic" can only be claimed with a valid certificate | Verification goal: Certificate validated | F1 `Marked as organic?` sends organic claims to `Request organic certificate Verification`; invalid certificates go to `Product Rejected` | `chk_organic`: an organic claim can only be stored once verified |
| L4 | Legal | Customers must not be shown stock that does not exist (misleading information) | Producer task: List products and availability | F2 `Stock remaining and listing approved?` and the daily availability check take out-of-stock items off sale | `chk_quantity` (stock never below 0); `product_available` set to false when stock is 0 |
| E1 | Ethical | Fair treatment of every producer | Producer goal: Produce sold | F1 every listing goes through the same validation and approval steps | F2 `validate_inventory_update` applies the same checks to everyone and only lets producers update their own products |
| E2 | Ethical | Producers keep control of their own prices | Producer task: Update seasonal inventory | F2 `Discount authorized?` only applies a discount the producer has agreed to | `chk_discount` (1 to 99 %, only with a yes); discount always worked out from the unchanged `normal_price` |
| S1 | Social | Many producers are small and not technical | Producer softgoal: Easy to use for non-technical producers | F1 `Resubmit Flagged information` tells them exactly what to fix. F2 `Send validation feedback` does the same for stock updates | Plain-language messages stored in `inventory_updates.message` |
| S2 | Social | Supporting seasonal local food and cutting waste | Marketplace goal / Producer task: Update seasonal inventory | F2 end-of-season check with optional discount instead of letting food go unsold | `discount_after_season`, `selling_price` |
| P1 | Professional | Reliable service when an outside system fails | Marketplace softgoal: Reliable fulfilment | F1 `Service Unavailable` error event retries 3 times every 10 minutes, then falls back to manual verification by an admin | `certificate_attempts` (max 3), `certificate_verified_by` records service or admin |
| P2 | Professional | Changes must be traceable | Marketplace softgoal: Transparent audit trail | F1 saves to the Product Database. F2 save failures are reported and the producer chooses retry or cancel, so nothing is silently lost | `audit_log` records every change; `update_request_id` stops an update being applied twice; `version` stops overwriting newer data |
| P3 | Professional | Working to a professional code | Development team | BCS Code of Conduct, version control, AI use declared in the README | Database password kept out of the repo (`.gitignore`) |

## Tension we balanced

Mandatory allergen, date and certificate checks slow producers down, which works against
"Easy to use for non-technical producers". We decided customer safety comes first, and
reduced the effort by giving clear feedback on exactly which fields need fixing.

## Known gaps (Task 2)

- Certificate verification uses a simulated external service.
- No time limit yet on listings waiting for admin approval.
- Orders, payment and weekly settlement from the SR model are not yet in the database.s
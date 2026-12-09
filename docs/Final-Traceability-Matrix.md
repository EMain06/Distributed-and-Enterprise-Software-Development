## Purpose

One matrix showing the full chain for each functionality: stakeholder goal (i*) > strategic BPMN > operational BPMN > Camunda implementation. Marked under Model Consistency and Task 2 Integration Readiness (15%) and Sprint 2 traceability.

*Drafted 9 Dec from the repo (i* SR v1.6, Strategic BPMN, F1 BPMN, F2 forms and db.py). Status column is honest about gaps.*

## Matrix

| i* element | Strategic BPMN | Operational BPMN | Implementation | Req | Status |
| --- | --- | --- | --- | --- | --- |
| Producer task "List Products & availability"; dependency Marketplace "Publish Product Listing" → Producer resource "Product Listing and availability" | Producer pool, Product Listing lane: New Product → Submit Product Details | F1: New Product Listing → submit product information | user task, form `ProductListing` | 1 | consistent |
| Customer quality "Accurate product information" (dependency on Producer) | Submit Product Details | F1: Validate Product Info → Valid Product Information? → Resubmit Flagged information | FEEL script `validation`; DB checks `chk_allergens`, `chk_has_date`, `chk_sale_bb` | 1, 15 | needs update: allergen lists, farm origin and description are not saved to the DB |
| Marketplace task "Request Certificate Check" → Verification goal "Certificate Verified"; Verification depends on "Certificate Details" | Certificate Verified? gateway; Verification Organisation pool: Verify Certificate (message flows both ways) | F1: Marked as organic? → Request organic certificate Verification (message flows to External Verification pool) → is certificate valid? | job `organicRequest`, `mock_certificate.py`, `products.organic_verified`, `chk_organic` | 3 | consistent |
| Marketplace quality "Reliable fulfilment" | not shown | F1: Service Unavailable boundary event → Retried > 3 Times? → Retry Loop timer → Manual Verify Certificate (Marketplace Admin lane) | `SERVICE_UNAVAILABLE` BPMN error, `Retried`, form `manual-certificate-verification`, `certificate_verified_by` | 3 | needs update: admin approval value bug |
| Marketplace task "Publish Product Listing" | end event "Product Info Submitted" | F1: Approve product listing → Listing Approved? → Save product data and publish → Notify Producer, Product Live | jobs `approveListing`, `DB-SaveListing`, `SendProductAccept`; table `products` | 1 | consistent |
| Producer task "Update Seasonal inventory" (help → "Easy to use for non-technical producers") | **no match** | F2 producer path: inventory update form → validate → determine availability → save → result message | form `Form_0kujifq`, jobs `validate-inventory-update`, `determine-product-availability`, `save-inventory-and-availability` | 2 | needs update: not in strategic BPMN; F2 workers not registered |
| Product unavailable at zero stock / available again when restocked in season (Customer resource "Product listings") | Validate Order (System Automation lane) uses availability | F2 daily timer R/P1D → Load products for review → check stock, seasonal dates and sale cut-off → mark unavailable / normal price / discounted price → save | `calculate_price_and_availability`, `recalculate_seasonal_availability`, `save_seasonal_availability` | 2 | needs update: only `load-products-for-review` runs |
| Producer quality "Easy to use for non-technical producers" | n/a | F1 resubmit loop; F2 "Please correct: {{validationMessage}}" | form helper text, `inventory_updates.message` | 11 | partly: F1 resubmit does not show which fields failed |
| Marketplace task "Record Audit Trail" / quality "Transparent audit trail" | Generate Audit Trail (Finance lane) | F1 save and notify tasks; F2 save tasks and save-failure review | `audit_log` table, `process_instance_key`, `version` check | 10 | consistent |

## Gaps found and fixed

- Strategic BPMN had no direct match for F1: fixed by adding the Product Listing lane (Submit Product Details, Certificate Verified? gateway) and the Verification Organisation pool, date ___
- Strategic BPMN still has **no inventory / seasonal availability activity** for F2: open
- `docs/Strategic-BPMN-Traceability.md` still says "No direct match" for both functionalities: needs re-exporting

## Final consistency check

- [ ]  Names match across i*, strategic BPMN, operational BPMN and Camunda
- [ ]  Every operational task is in the matrix
- [ ]  Every requirement used by F1 / F2 appears at least once
- [ ]  Matrix exported to the repo (e.g. `docs/Final-Traceability.md`)
- Checked by: ___ on ___

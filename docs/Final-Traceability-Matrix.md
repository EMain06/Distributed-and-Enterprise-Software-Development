# Final Traceability Matrix

## Purpose

One matrix showing the full chain for each functionality: **stakeholder goal (i\*) → strategic BPMN → operational BPMN → Camunda implementation**. Marked under *Model Consistency and Task 2 Integration Readiness (15%)* and Sprint 2 traceability.

## Matrix

| i\* element | Strategic BPMN | Operational BPMN | Implementation | Req | Status |
|---|---|---|---|---|---|
| Producer task "List Products & availability"; dependency Marketplace "Publish Product Listing" → Producer resource "Product Listing and availability" | Producer pool → Product Listing lane: Submit Product Details → Certificate Verified? → Product Info Submitted | F1: New Product Listing → submit product information | User task, form `ProductListing` | 1 | ✅ Consistent |
| Customer quality "Accurate product information" (dependency on Producer) | Submit Product Details | F1: Validate Product Info → Valid Product Information? → Resubmit Flagged information | FEEL script `validation`; DB checks `chk_allergens`, `chk_has_date`, `chk_sale_bb` | 1, 15 | ⚠️ Needs update: allergen lists, farm origin and description are not saved to the DB |
| Marketplace task "Request Certificate Check" → Verification goal "Certificate Verified"; Verification depends on "Certificate Details" | Certificate Verified? gateway; Verification Organisation pool: Verify Certificate (message flows both ways) | F1: Marked as organic? → Request organic certificate Verification (message flows to External Verification pool) → Is certificate valid? | Job `organicRequest`, `mock_certificate.py`, `products.organic_verified`, `chk_organic` | 3 | ✅ Consistent |
| Marketplace quality "Reliable fulfilment" | Not shown | F1: Service Unavailable boundary event → Retried > 3 Times? → Retry Loop timer → Manual Verify Certificate (Marketplace Admin lane) | `SERVICE_UNAVAILABLE` BPMN error, `Retried`, form `manual-certificate-verification`, `certificate_verified_by` | 3 | ✅ Database records who verified the certificate in `service_verified_by` = `admin` or `service` |
| Marketplace task "Publish Product Listing" | End event "Product Info Submitted" | F1: Approve product listing → Listing Approved? → Save product data and publish → Notify Producer, Product Live | Jobs `approveListing`, `DB-SaveListing`, `SendProductAccept`; table `products` | 1 | ✅ Consistent |
| Producer task "Update Seasonal inventory" (help → "Easy to use for non-technical producers") | Marketplace pool → Inventory Management lane: Validate inventory update → Valid gateway → Update Stock → Updated / Rejected | F2 producer path: inventory update form → validate → determine availability → save → result message | Form `Form_0kujifq`; jobs `validate-inventory-update`, `determine-product-availability`, `save-inventory-and-availability` | 2 | ✅ Consistent |
| Product unavailable at zero stock / available again when restocked in season (Customer resource "Product listings") | Validate Order (System Automation lane) uses availability | F2 daily timer `R/P1D` → Load products for review → check stock, seasonal dates and sale cut-off → mark unavailable / normal price / discounted price → save | `calculate_price_and_availability`, `recalculate_seasonal_availability`, `save_seasonal_availability` | 2 | ✅ Implemented and tested |
| Producer quality "Easy to use for non-technical producers" | n/a | F1 resubmit loop; F2 "Please correct: `{{validationMessage}}`"; F2 save-failure feedback → Retry / Cancel | Form helper text, `validationMessage`; F2 Save Failure Action Form (`Form_1suxsm8`), `saveMessage`, `saveAction` | 11 | 🟡 Partly: F1 resubmission does not identify failed fields. F2 validation feedback and Retry/Cancel recovery tested |
| Marketplace task "Record Audit Trail" / quality "Transparent audit trail" | Generate Audit Trail (Finance lane) | F1 save and notify tasks; F2 save tasks and save-failure review | `audit_log` table, `process_instance_key`, `version` check | 10 | 🟡 Partly: save and availability changes are logged; logging of save failures and Retry/Cancel actions is not confirmed |

### Requirement key

| ID | Requirement |
|---|---|
| 1 | Producer Adding Product |
| 2 | Producer Editing Product Info |
| 3 | Product Certificate Authenticator |
| 10 | System must provide transparent financial audit trails |
| 11 | The product management interface must be intuitive and easy for producers with limited technical knowledge |
| 15 | Customers must be able to view information about the product |

## Gaps found and fixed

- **F1:** Strategic mapping updated to match the Product Listing lane and certificate verification.
- **F2:** Workers implemented and tested, confirmed by Sam. F2 inventory-update mapping added to the strategic BPMN through Validate inventory update → Update Stock. Seasonal checks and discounts are not explicitly shown.

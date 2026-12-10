# LESP Evaluation: Bristol Regional Food Network
 
Legal, Ethical, Social and Professional issues across our two functionalities:
F1 Listing and Verification, and F2 Inventory and Seasonal Availability Management.
Each row links back to an element in our i* SR model, the BPMN step that handles it,
and the evidence in our implementation (database in `database/`).
 
## Traceability table
 
| # | Type | Issue | i* SR element | Where it is handled (BPMN) | Evidence in implementation |
|---|------|-------|---------------|----------------------------|----------------------------|
| L1 | Legal | Allergen information must be given before food is bought online, so a producer has to confirm it before a listing goes live (Food Information Regulations 2014; Food Information (Amendment) (England) Regulations 2019) | Customer softgoal: Accurate product information | F1 `Validate Product Info` flags the listing if `allergenInformationConfirmed` is not true, and the producer must resubmit | `products.chk_allergens`: the database refuses a product without the producer's allergen confirmation. The allergen list itself is not stored yet (see Known gaps) |
| L2 | Legal | Food must not be sold after its use-by date (Food Information Regulations 2014; Regulation (EU) No 1169/2011, Art. 24). We also stop sales at the best-before date as a stricter policy choice | Customer softgoal: Accurate product information | F1 validation requires a best-before or use-by date and rejects a sale end date after best-before. F2 `Past permitted sale date?` marks the product unavailable | `chk_has_date`, `chk_sale_bb`, `chk_sale_useby`; `recalculate_seasonal_availability` sets `saleCutoffPassed` |
| L3 | Legal | "Organic" can only be claimed with a valid certificate (Regulation (EU) 2018/848, Arts. 30 and 35) | Verification goal: Certificate validated | F1 `Marked as organic?` sends organic claims to `Request organic certificate Verification`; invalid certificates go to `Product Rejected` | `chk_organic`: an organic claim can only be stored once verified |
| L4 | Legal | Customers must not be shown stock that does not exist (misleading information) | Producer task: List products and availability | F2 `Stock remaining and listing approved?` and the daily availability check take out-of-stock items off sale | `chk_quantity` (stock never below 0); `product_available` set to false when stock is 0 |
| L5 | Legal | Producer personal data must be limited to what is needed (UK GDPR, Art. 5(1)(c); Data Protection Act 2018) | Producer depends on Marketplace for: Product listings | F2 `Validate inventory update` checks the producer owns the product | `producers` table holds only business name and email; database password kept out of the repository |
| E1 | Ethical | Fair treatment of every producer | Producer goal: Produce sold | F1 every listing goes through the same validation and approval steps | F2 `validate_inventory_update` applies the same checks to everyone and only lets producers update their own products |
| E2 | Ethical | Producers keep control of their own prices | Producer task: Update seasonal inventory | F2 `Discount authorized?` only applies a discount the producer has agreed to | `chk_discount` (1 to 99 %, only with a yes); discount always worked out from the unchanged `normal_price` |
| S1 | Social | Many producers are small and not technical | Producer softgoal: Easy to use for non-technical producers | F1 `Resubmit Flagged information` tells them exactly what to fix. F2 `Send validation feedback` does the same for stock updates | Plain-language messages stored in `inventory_updates.message` |
| S2 | Social | Supporting seasonal local food and cutting waste | Marketplace goal / Producer task: Update seasonal inventory | F2 end-of-season check with optional discount instead of letting food go unsold | `discount_after_season`, `selling_price` |
| P1 | Professional | Reliable service when an outside system fails | Marketplace softgoal: Reliable fulfilment | F1 `Service Unavailable` error event retries 3 times every 10 minutes, then falls back to manual verification by an admin | `certificate_attempts` (max 3), `certificate_verified_by` records service or admin |
| P2 | Professional | Changes must be traceable | Marketplace softgoal: Transparent audit trail | F1 saves to the Product Database. F2 save failures are reported and the producer chooses retry or cancel, so nothing is silently lost | `audit_log` records every change; `update_request_id` stops an update being applied twice; `version` stops overwriting newer data |
| P3 | Professional | Working to a professional code (BCS, 2022) | Development team | Version control, AI use declared in the README | Database password kept out of the repo (`.gitignore`); worker account needs no delete rights |
 
## Summary
 
Our LESP issues come straight from the people in our i* SR model, and we built them into F1, F2 and the database. On the legal side, a product cannot go live unless the producer confirms the allergen information and gives a best-before or use-by date, organic claims have to pass a certificate check, and anything out of stock or past its date gets taken off sale (Food Information Regulations 2014; Regulation (EU) 2018/848). We also only keep a business name and email for each producer (UK GDPR). For ethical and social, every producer goes through the same checks and stays in control of their own prices, and if something is wrong the form tells them exactly what to fix, which really matters because a lot of them are small farms and not very technical. The end-of-season discount also helps cut food waste. For professional, if the certificate service goes down we retry and then pass it to an admin so nothing gets lost, every change is logged, and we kept the database password out of the repo (BCS, 2022).
 
## Tension we balanced
 
Mandatory allergen, date and certificate checks slow producers down, which works against
"Easy to use for non-technical producers". We decided customer safety comes first, and
reduced the effort by giving clear feedback on exactly which fields need fixing.
 
## Known gaps (Task 2)
 
- Only the producer's allergen confirmation is stored. The allergen list itself is not yet
  saved or shown to customers; Task 2 should store it per product and display it before purchase.
- Certificate verification uses a simulated external service.
- No time limit yet on listings waiting for admin approval.
- Orders, payment and weekly settlement from the SR model are not yet in the database.
 
## References
 
BCS, The Chartered Institute for IT (2022) *Code of Conduct for BCS Members*. Version 8.
Swindon: BCS. Available from: https://www.bcs.org/media/2211/bcs-code-of-conduct.pdf
[Accessed 9 December 2026].
 
Data Protection Act 2018, c. 12. Available from: https://www.legislation.gov.uk/ukpga/2018/12
[Accessed 9 December 2026].
 
Food Information (Amendment) (England) Regulations 2019 (SI 2019/1218) [Natasha's Law].
Available from: https://www.legislation.gov.uk/uksi/2019/1218/made [Accessed 9 December 2026].
 
Food Information Regulations 2014 (SI 2014/1855). Available from:
https://www.legislation.gov.uk/uksi/2014/1855 [Accessed 9 December 2026].
 
Regulation (EU) No 1169/2011 of the European Parliament and of the Council of 25 October 2011
on the provision of food information to consumers (as retained in UK law). Available from:
https://www.legislation.gov.uk/eur/2011/1169 [Accessed 9 December 2026].
 
Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016
(UK GDPR, as retained in UK law). Available from: https://www.legislation.gov.uk/eur/2016/679
[Accessed 9 December 2026].
 
Regulation (EU) 2018/848 of the European Parliament and of the Council of 30 May 2018 on
organic production and labelling of organic products (as retained in UK law). Available from:
https://www.legislation.gov.uk/eur/2018/848 [Accessed 9 December 2026].

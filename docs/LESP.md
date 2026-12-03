
# LESP Evaluation: Producer Product Listing (Use Case 1)

Legal, Ethical, Social and Professional issues for the Bristol Regional Food Network listing process, and where each one is handled in our models and Camunda build.

## Traceability table

| # | Type | Issue | Stakeholder (i*) | BPMN element | Camunda / implementation decision |
|---|------|-------|------------------|--------------|-----------------------------------|
| L1 | Legal | Customers must get allergen info before buying online (Food Information Regulations 2014, retained Reg. 1169/2011) | Customer goal: buy safe food | `submit product information`, `Validate Mandatory fields` | Required checklist of the 14 allergens on the submit form, plus a required confirmation tick. A listing cannot be submitted without it. |
| L2 | Legal | "Organic" can only be used for certified products (Organic Products Regulations 2009) | Customer softgoal: trust in claims | `Organic Certificate provided?`, `verify organic certificate`, `is certificate valid?` | Certificate reference becomes required only when the organic box is ticked. An invalid certificate goes down the rejection path. |
| L3 | Legal | Producer personal data (UK GDPR, Data Protection Act 2018) | Producer depends on Network to protect their data | `submit product information` | Listing form asks only for product data. No personal details are collected again at this step (data minimisation). |
| L4 | Legal | Prices shown to consumers must include VAT (Price Marking Order 2004) | Customer softgoal: clear pricing | `submit product information` | Price field labelled "incl. VAT", minimum £0.01. |
| E1 | Ethical | Fair treatment of every producer, big or small | Producer softgoal: fair access to market | `information valid?`, `business rules valid?` | Every listing goes through the same automated gateways, so approval does not depend on who the producer is. |
| S1 | Social | Supporting local farms and short supply chains | Network strategic goal: grow the local food economy | Strategic BPMN | Required "Farm or origin" field so customers can see where food comes from (also supports traceability, retained Reg. 178/2002 Art. 18). |
| S2 | Social | Digital exclusion of small, non-technical producers | Producer softgoal: easy to use | All producer user tasks | Short forms, plain-language labels, help text on fields, and the feedback loop sends the producer back to fix errors instead of rejecting outright. |
| P1 | Professional | BCS Code of Conduct: competence, public interest, honesty | Development team | Whole repo | Commit history, README setup notes, and declared AI use in line with UWE guidance. |
| P2 | Professional | Reliable, testable process | Admin and Producer | Gateway conditions | Fixed the broken `ValidationApproved` condition. Gateways use explicit true/false conditions. |

## Tension we balanced

Mandatory allergen and certificate checks slow producers down (S2 easy to use) but protect customers (L1, L2). We chose customer safety and put the friction where it is needed. The certificate field only appears when an organic claim is made.

## Known gaps (Task 2)

- Best-before date is optional. It should become required for perishable categories.
- No timer boundary event yet for listings left in review too long.

## References

- Food Information Regulations 2014 (SI 2014/1855).
- Organic Products Regulations 2009 (SI 2009/842).
- Data Protection Act 2018; UK GDPR.
- Price Marking Order 2004 (SI 2004/102).
- BCS (2022) *Code of Conduct for BCS Members*.
- Food Standards Agency (2023) *Allergen guidance for food businesses*.

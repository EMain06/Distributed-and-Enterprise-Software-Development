# Strategic BPMN – Traceability Matrix

Maps each major business process from the Bristol Regional Food Network case study to the strategic BPMN model, the stakeholders involved and the requirements it covers.

![Strategic BPMN model](Assests/StrategicBPMN.png)

## Traceability Matrix

| Business process | Scope | BPMN match | Stakeholders | Requirements | Coverage | Note |
|---|---|---|---|---|---|---|
| Product listing and publication | F1 – Listing and Verification | Producer pool → Product Listing lane: Submit Product Details → Certificate Verified? → Product Info Submitted | Producers, Certificate Verification, Customers | 1 | Partial | |
| Organic-certification verification | F1 – Listing and Verification | Producer → Product Listing: Certificate Verified? gateway; Verification Organisation pool: Verify Certificate task | Producers, Certificate Verification | 3 | Partial | |
| Inventory and seasonal availability | F2 – Inventory and Seasonal Availability | Marketplace → Inventory Management lane: Validate inventory update → Valid gateway → Update Stock → Updated / Rejected | Customers, Producers | 2 | Partial | Order validation uses availability information. Detailed rules belong in the operational BPMN. |
| Customer ordering | Wider Marketplace | Place an order (Customer pool); Validate Order, Split Multi Vendor Orders (Marketplace → System Automation lane) | Customers, Producers | 4, 6 | Covered at strategic level | |
| Order preparation and delivery/collection coordination | Wider Marketplace | Order Received, Accept and Prepare Orders (Producer pool); Communicate delays and Deliver Updates (Marketplace → Customer Service lane); Receive Delivery or Collection information (Customer pool) | Producers, Customers, Delivery Service | 7, 8, 17 | Covered at strategic level | Does not show the 48-hour minimum lead time. |
| Payments and producer settlement | Wider Marketplace | Trigger payment request, Payment received? (Marketplace → System Automation lane); Apply 5% commission, Generate Audit Trail, Weekly Settlements (Marketplace → Finance lane); Receive Payment Settlements (Producer pool) | Customers, Producers, Payment Providers | 5, 9, 10 | Covered at strategic level | |
| Food quality and traceability | Wider Marketplace | Customer queries and quality issues (Marketplace pool → Customer Service lane) | Customers, Producers | – | Partial | |
| Sustainability – food miles | Wider Marketplace | No direct match | Producers, Customers | – | No direct match | |
| Surplus produce and discounts | Wider Marketplace | No direct match | Customers, Producers | – | No direct match | |
| Community information | Wider Marketplace | No direct match | Producers, Customers | – | No direct match | |

## Requirement key

| ID | Requirement | MoSCoW | Type |
|---|---|---|---|
| 1 | Producer Adding Product | Must | Functional |
| 2 | Producer Editing Product Info | Must | Functional |
| 3 | Product Certificate Authenticator | Must | Functional |
| 4 | Consumer able to Buy Products | Must | Functional |
| 5 | Payment | Must | Functional |
| 6 | Multi-Vendor Baskets | Must | Functional |
| 7 | Producer view incoming Orders | Must | Functional |
| 8 | System must provide producers 48 hours' notice to prepare orders | Must | Non-Functional (Quality) |
| 9 | System must provide weekly payments to producers | Must | Functional |
| 10 | System must provide transparent financial audit trails | Must | Functional |
| 17 | Customers must be informed about delivery/collection information | Must | Functional |

## Stakeholder key

| ID | Stakeholder | Type | Engagement strategy |
|---|---|---|---|
| SH-2 | Customers | External | Keep Satisfied |
| SH-3 | Payment Providers | External | Keep Informed |
| SH-5 | Producers | Internal | Manage Closely |
| SH-9 | Delivery Service | External | Keep Informed |
| SH-10 | Certificate Verification | External | Keep Informed |

![Strategic BPMN detail](images/strategic-bpmn-2.png)

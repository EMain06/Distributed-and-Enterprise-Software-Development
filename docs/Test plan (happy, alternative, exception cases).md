# S3: Test plan (happy, alternative, exception cases)

Due: December 1, 2026
Person: Lonique Mayoua
Status: Done

## Test Plan

| Test case | Test scenario | Test type | Expected result |
| --- | --- | --- | --- |
| 1 | Producer registers for a marketplace account using valid details | Happy | Account is successfully created. |
| 2 | Producer attempts to register using an email address already in use | Exception | Registration is rejected and an appropriate error message is displayed. |
| 3 | Producer logs into their account using valid credentials | Happy | Producer is successfully logged in. |
| 4 | Producer attempts to log in using an incorrect password | Exception | Access is denied and an error message is displayed. |
| 5 | Producer creates a product listing with a valid product name, description and price | Happy | Product listing is saved successfully. |
| 6 | Producer creates a product listing without entering a required product name | Exception | System prevents submission and requests the missing information. |
| 7 | Producer enters a negative or invalid product price | Exception | System rejects the invalid price. |
| 8 | Producer edits an existing product description | Happy | Updated description is saved and displayed correctly. |
| 9 | Producer removes a product listing from the marketplace | Happy | Product is removed from customer-facing listings. |
| 10 | Customer attempts to register using an email address already in use | Exception | Registration is rejected and an appropriate error message is displayed. |
| 11 | Customer logs into their account using valid credentials | Happy | Producer is successfully logged in. |
| 12 | Customer attempts to log in using an incorrect password | Exception | Access is denied and an error message is displayed. |
| 13 | Customer searches for a product that does not exist | Alternative | System displays an appropriate message indicating no matching products were found. |
| 14 | Customer views a product's price and description | Happy | Correct product information is displayed. |
| 15 | Customer views the farm origin of a product | Happy | Correct producer and farm origin information is displayed. |
| 16 | Customer views the harvest date of a product | Happy | Correct harvest date is displayed. |
| 17 | Customer views a product's seasonal availability information | Happy | Correct seasonal availability information is displayed. |
| 18 | Producer updates the available stock quantity | Happy | Updated inventory is saved successfully. |
| 19 | Producer attempts to enter a negative stock quantity | Exception | System rejects the invalid stock value. |
| 20 | Producer updates stock levels to zero | Alternative | Product is marked as unavailable for purchase. |
| 21 | Product passes its seasonal availability date | Alternative | DMN returns an unavailable status. |
| 22 | Product remains within its seasonal dates and meets the minimum stock requirement | Happy | DMN returns an available status. |
| 23 | Product is within its seasonal dates but falls below the minimum stock requirement | Alternative | DMN returns an unavailable status. |
| 24 | Product has passed its seasonal date and falls below the minimum stock requirement | Exception | DMN returns an unavailable status regardless of stock conditions. |
| 25 | Producer saves updated product availability information | Happy | Changes are saved and reflected in the marketplace. |
| 26 | Customer attempts to add an unavailable product to their basket | Exception | System prevents the unavailable product from being purchased. |
| 27 | Customer adds an available product to their basket | Happy | Product is successfully added to the basket. |
| 28 | Customer updates the quantity of a product in their basket | Happy | Basket quantity and total price are recalculated correctly. |
| 29 | Customer attempts to order more units than are available in stock | Exception | System prevents the order from exceeding available inventory. |
| 30 | Customer removes a product from their basket | Happy | Product is removed and the basket total is updated. |
| 31 | Customer places an order containing products from multiple producers | Happy | Order is processed with the correct products and producer information. |
| 32 | Customer attempts to place an order without adding any products | Exception | System prevents checkout and requests that products be added. |
| 33 | Customer submits an order successfully | Happy | Order is recorded and an order confirmation is generated. |
| 34 | Producer receives an incoming customer order | Happy | Producer can view the order and its details. |
| 35 | Producer views an order with less than 48 hours' preparation notice | Exception | System identifies that the minimum preparation lead time has not been met and prevents the order from being accepted for that timeframe. |
| 36 | Customer places an order with at least 48 hours' preparation notice | Happy | Order meets the minimum preparation lead-time requirement. |
| 37 | Producer views their incoming orders | Happy | Only relevant orders and their details are displayed. |
| 38 | Customer completes payment using valid payment information | Happy | Payment is successfully processed. |
| 39 | Customer attempts payment using invalid payment information | Exception | Payment is rejected and an appropriate error message is displayed. |
| 40 | Payment provider returns a failed transaction | Exception | Order is not confirmed as successfully paid. |
| 41 | Customer attempts to submit the same payment more than once | Exception | System prevents duplicate payment processing. |
| 42 | Marketplace calculates its 5% commission on a successful order | Happy | Commission is correctly calculated as 5% of the applicable order value. |
| 43 | Marketplace calculates the producer's remaining amount after commission | Happy | Producer receives the correct amount after the 5% commission deduction. |
| 44 | Customer views their completed order details | Happy | Correct products, quantities, prices and order information are displayed. |
| 45 | Producer views their completed order details | Happy | Correct order information is available to the relevant producer. |
| 46 | Customer views food-mile information associated with a product | Happy | Relevant food-mile information is displayed correctly. |
| 47 | Customer attempts to access traceability information that has not been provided | Alternative | System indicates that the information is unavailable rather than displaying incorrect information. |
| 48 | Producer updates product information after an existing order has been placed | Alternative | Updated product information is saved without incorrectly changing the details of the existing order. |
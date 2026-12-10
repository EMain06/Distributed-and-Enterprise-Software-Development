# S3: DMN decision table for availability

Due: December 2, 2026
Person: Lonique Mayoua
Status: Done

## Decision: Determine Product Availability

### Hit policy: U

| **U – Unique** | Only one rule can match. |
| --- | --- |

| **Rule** | **belowMinimumStock** | **pastSeasonalDate** | **pastSaleCutOff** | **availabilityStatus** |
| --- | --- | --- | --- | --- |
| 1 | False | False | False | Available |
| 2 | False | False | True | Unavailable |
| 3 | False | True | False | Unavailable |
| 4 | False | True | True | Unavailable |
| 5 | True | False | False | Unavailable |
| 6 | True | False | True | Unavailable |
| 7 | True | True | False | Unavailable |
| 8 | True | True | True | Unavailable |

**Input and output definitions**

| **Variable** | **Type** | **Definition** |
| --- | --- | --- |
| pastSeasonalDate | Boolean | True if the product is past its seasonal date. |
| belowMinimumStock | Boolean | True if stock is below the minimum stock holding requirement. |
| pastSaleCutOff | Boolean | True if stock is out of date |
| availabilityStatus | String | Returns Available or Unavailable. |

**Decision logic**

The product is Available only when it is not past its seasonal date and stock is not below the minimum stock holding requirement. If either condition fails, the product is Unavailable. 

**Alignment with the supplied models**

This table is based on the Availability Review subprocess in the inventory-management BPMN: the process checks stock, seasonal dates and sale cut-off; the visible decision gateways then check whether the product is past its seasonal date, if its in date and whether stock is below the minimum stock holding requirement. The unavailable route leads to the task “Mark product unavailable”.

Producers must provide product availability timeframes, the platform must support seasonal inventory updates, and customers must see seasonal availability indicators.
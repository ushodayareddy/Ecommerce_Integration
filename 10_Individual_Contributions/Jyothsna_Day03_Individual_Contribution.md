# Day 03 Individual Contribution: Gunda Jyothsna Sree

**Project:** ShopSphere E-Commerce Data Integration  
**Role:** Database & SQL Developer  
**Date:** 23 December 2026  
**GitHub:** [Jyothsnasree2005](https://github.com/Jyothsnasree2005) | [Pull request #1](https://github.com/ushodayareddy/Ecommerce_Integration/pull/1)

## Implementation and contribution

- Designed and created the MySQL database `shopsphere_ecommerce_db` with six relational tables, primary and foreign keys, uniqueness constraints and indexes.
- Loaded the five cleaned datasets with Python and normalized the unified order rows into Orders and Order_Items. Preserved source identifiers and kept excluded records separate from the clean tables.
- Implemented SQL business analysis queries, the `vw_order_summary` view and the six-rule `vw_reconciliation_report` view.
- Verified SQL KPI values against cleaned CSV data and generated `reconciliation_report.csv`.
- Tested the one-time loader's duplicate prevention via a second execution, which stopped before inserting records.
- Responded to the automated review by replacing dynamic SQL construction with fixed SQL statements and parameterized data values. The updated loader requires a fresh review check.

## Database validation

| Table | Loaded rows |
|---|---:|
| Customers | 499 |
| Products | 100 |
| Orders | 1,987 |
| Order_Items | 1,987 |
| Payments | 1,939 |
| Deliveries | 1,840 |
| **Total** | **8,352** |

## Verified business KPIs

| Metric | Result |
|---|---:|
| Total orders | 1,987 |
| Website orders | 996 |
| Mobile orders | 991 |
| Website order value | INR 35,959,200 |
| Mobile order value | INR 35,429,700 |
| Total order value | INR 71,388,900 |
| Successful payment receipts | INR 60,080,800 |

Order value includes all order statuses; successful receipts are not necessarily net recognized revenue. Cancelled and returned orders are excluded for the top-product and top-customer rankings.

## Reconciliation

| Rule | Issue | Cleaned-data count |
|---|---|---:|
| R01 | Missing payment | 48 |
| R02 | Payment without matching order | 0 |
| R03 | Successful payment amount mismatch | 4 |
| R04 | Cancelled order with successful payment | 1 |
| R05 | Paid order without delivery | 84 |
| R06 | Cancelled order marked delivered | 1 |
| | **Total** | **138** |

The exported CSV contained 138 distinct rule/order pairs, with no duplicate rows; all matched independently recomputed findings from the cleaned datasets.

### Raw and excluded records

- PAY1950 references UNKNOWN001 and is present in the team's excluded/unmatched payment reports, not in the cleaned database. Thus R02 is zero in the clean scope and one in the raw unmatched-payment audit.
- PAY0076 has a failed payment with an amount difference of INR 100. The team source mismatch report contains five rows; R03 counts four because it compares successful payments only.
- Rejected order MOB0983 explains the decrease from 49 to 48 missing-payment orders and 148 to 147 orders without delivery (regardless of payment status).
- The cleaning process retained 11 rejected orders, 11 excluded payments and 10 excluded deliveries separately for audit.

## Testing and challenges

| Test | Observed result |
|---|---|
| Python to MySQL connection | Successful after correcting authentication |
| Schema and views | Six tables and two views confirmed |
| Data loading | 8,352 rows; counts matched |
| Duplicate prevention | Repeat loading stopped; rollback preserved data |
| KPI checks | All five core KPIs matched CSV results |
| Reconciliation export | 138 verified findings |
| Static SQL security remediation | Revised to fixed SQL and bound values; automated recheck pending |

Authentication error 1045 was resolved by entering the correct MySQL password. Cleaned-data availability was managed by implementing the schema and queries first, and importing data after the ETL handoff. I learned foreign-key loading order, transactional validation, SQL aggregation, reconciliation scope and pull-request collaboration.

The loader is for the agreed initial cleaned snapshot, not an incremental upsert engine. Final dashboard integration and pull request merge require team approval. Original execution evidence is supplied separately in the screenshots folder; the final team PDF should combine all individual contributions.

# ShopSphere – E-Commerce Data Integration

## Day 03 – Project Implementation Report

**Date:** 23 December 2026  
**Project:** E-Commerce Data Integration  
**Platform:** GitHub

---

## 1. Executive Summary

ShopSphere maintains separate website and mobile application
datasets, resulting in inconsistent identifiers, duplicate orders,
payment discrepancies and incomplete delivery information.

The project consolidates these datasets into a centralized
MySQL database for business intelligence and reconciliation.

## 2. Source Data

Six synthetic datasets were prepared.

- Website Orders
- Mobile Orders
- Customers
- Products
- Payments
- Deliveries

## 3. Data Profiling

The following data quality checks were performed.

- Missing value identification
- Duplicate record detection
- Invalid value detection
- Data type verification
- Referential integrity validation
- Identifier inconsistency detection

Output file: Source_Data_Profiling_Report.xlsx

## 4. Data Mapping

Website and mobile application identifiers were standardized
using customer and product mapping techniques.

Product identifier ITEM501 was mapped to PROD101.
Ambiguous customer matches were separated for manual review.

Output file: Data_Mapping_Report.xlsx

## 5. Data Cleaning

Python and Pandas were used to clean and validate records.

| Description      | Count |
| ---------------- | ----: |
| Input Orders     | 2,000 |
| Duplicate Orders |     2 |
| Rejected Orders  |    11 |
| Valid Orders     | 1,987 |

Rejected records were preserved separately for auditing.

## 6. Database Implementation

Database name: shopsphere_ecommerce_db

| Table       | Records |
| ----------- | ------: |
| Customers   |     499 |
| Products    |     100 |
| Orders      |   1,987 |
| Order_Items |   1,987 |
| Payments    |   1,939 |
| Deliveries  |   1,840 |
| Total       |   8,352 |

Primary keys, foreign keys, uniqueness constraints and indexes
were implemented to maintain database integrity.

## 7. Business Intelligence Analysis

SQL analysis was implemented to support:

- Order value analysis
- Website and mobile comparison
- Customer purchase analysis
- Product performance
- Payment analysis
- Delivery analysis
- Order reconciliation

Total order value: INR 71,388,900

Successful payment receipts: INR 60,080,800

## 8. Order Reconciliation Engine

Six reconciliation rules were implemented.

| Issue                                     | Findings |
| ----------------------------------------- | -------: |
| Orders without payment                    |       48 |
| Payments without matching orders          |        0 |
| Successful payment mismatches             |        4 |
| Cancelled orders with successful payments |        1 |
| Paid orders without delivery              |       84 |
| Cancelled orders marked delivered         |        1 |
| Total                                     |      138 |

These results represent the cleaned MySQL dataset.

## 9. Incremental Data Loading

A separate SQLite database was used to demonstrate
incremental processing and duplicate prevention.

| Metric                      | Result |
| --------------------------- | -----: |
| Initial Orders              |  1,987 |
| Incoming Records            |     65 |
| New Orders                  |     50 |
| Final Orders                |  2,037 |
| Additional Orders on Replay |      0 |

## 10. Testing and Validation

The team completed 12 acceptance and validation checks.

Testing covered:

- Customer matching
- Product mapping
- Duplicate order prevention
- Payment mismatch detection
- Missing delivery identification
- Cancelled order validation
- Incremental loading
- Data consistency

All 12 reported checks passed on the synthetic dataset.

## 11. Challenges and Solutions

| Challenge                       | Solution                               |
| ------------------------------- | -------------------------------------- |
| Different product identifiers   | Product mapping lookup                 |
| Shared customer phone numbers   | Manual review queue                    |
| Duplicate records               | Duplicate detection                    |
| Invalid order records           | Separate rejected dataset              |
| MySQL authentication error      | Corrected local credentials            |
| Duplicate database loading      | Transactional validation               |
| Dynamic SQL warnings            | Fixed queries and parameterized values |
| Repeated incremental processing | Idempotency checks                     |

## 12. Power BI Management Dashboard

The Power BI dashboard was developed by Shreya to provide
interactive business intelligence and management reporting.

### 12.1 Dashboard Components

- Total Orders
- Website and Mobile Orders
- Total Order Value
- Successful Payment Receipts
- Monthly Order Value Trends
- Website vs Mobile Sales
- Top 10 Products by Sales
- Top 10 Customers by Order Value
- Payment Status Distribution
- Delivery Status Distribution
- City-wise Order Value

### 12.2 Interactive Filters

- Order Date
- Customer City
- Product Category
- Source System
- Order Status

### 12.3 KPI Validation

| Metric              | SQL Reference | Power BI Display |
| ------------------- | ------------: | ---------------: |
| Total Orders        |         1,987 |           1.987K |
| Website Orders      |           996 |              996 |
| Mobile Orders       |           991 |              991 |
| Total Order Value   |   ₹71,388,900 |              71M |
| Successful Payments |   ₹60,080,800 |              60M |

The dashboard KPI values match the SQL reference values
at the displayed precision.

### 12.4 Supporting Documents

- [Power BI Dashboard](../06_PowerBI/ShopSphere_Dashboard.pbix)
- [Dashboard Preview](../08_Screenshots/70_Final_Dashboard.png)
- [Architecture Diagram](ShopSphere_Architecture.png)
- [Testing Report](../12_Testing/ShopSphere_Testing_Validation_Report.docx)

### 12.5 Final Dashboard Validation

The updated Power BI dashboard includes Product Category
Performance and a Reconciliation Issues KPI.

| Validation Metric                 | Observed Result |
| --------------------------------- | --------------: |
| Total Orders                      |           1,987 |
| Mobile Orders                     |             991 |
| Total Reconciliation Findings     |             138 |
| Bangalore Orders                  |             259 |
| Bangalore Reconciliation Findings |              19 |

The supplied screenshots demonstrate changes in dashboard
metrics when the city filter is applied.

- [Updated City Filter](../08_Screenshots/69_Updated_City_Filter.png)
- [Final Dashboard](../08_Screenshots/70_Final_Dashboard.png)

## 13. Conclusion

The ShopSphere project integrates multiple e-commerce data
sources into a centralized MySQL database using Python and SQL.

The solution supports data profiling, mapping, cleaning,
incremental processing demonstrations, business intelligence,
order reconciliation and interactive dashboard reporting.

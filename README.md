# ShopSphere -- E-Commerce Data Integration Platform

## Overview

ShopSphere integrates e-commerce data from multiple operational sources
and presents consolidated business insights through SQL analysis and a
Power BI dashboard.

## Source Data

-   Website Orders
-   Mobile Orders
-   Customer Master
-   Product Master
-   Payment Transactions
-   Delivery Info

## Technology Stack

-   Python and Pandas -- data profiling, cleaning, mapping and
    integration
-   MySQL -- relational database and SQL analysis
-   Power BI Desktop -- dashboard and interactive reporting
-   GitHub -- source control and collaboration

## Architecture / Workflow

1.  Collect the six source datasets.
2.  Profile, clean, map and integrate records using Python/Pandas.
3.  Load processed data into the `ShopSphere_Ecommerce_DB` MySQL
    database.
4.  Run SQL business analysis and reconciliation checks.
5.  Explore results in the Power BI dashboard.

See `ShopSphere_Architecture_Diagram.png` for the architecture overview.

## Database

Database: `ShopSphere_Ecommerce_DB`

Logical tables: - `Customers` - `Products` - `Orders` - `Order_Items` -
`Payments` - `Deliveries`

Run the supplied SQL scripts in the order documented by the database
team. Confirm script filenames and execution order against the
repository before use.

## Cleaned Data

The team reported these cleaned CSV outputs: \| File \| Records reported
\| \|---\|---:\| \| `cleaned_customers.csv` \| 499 \| \|
`cleaned_products.csv` \| 100 \| \| `cleaned_orders.csv` \| 1,987 \| \|
`cleaned_payments.csv` \| 1,939 \| \| `cleaned_deliveries.csv` \| 1,840
\|

## Dashboard

Power BI report: `ShopSphere_Dashboard.pbix`

Includes: - Total Orders, Website Orders and Mobile Orders - Total Order
Value and Successful Payment Receipts - Monthly Order Value Trend -
Website vs Mobile Sales - Top 10 Products by Sales - Top 10 Customers by
Order Value - Payment Status and Delivery Status distributions -
City-wise Order Value

Slicers: Order Date, Customer City, Product Category, Sales Channel and
Order Status.

## KPI Reference Values

  Metric                               Reference
  ------------------------------- --------------
  Total Orders                             1,987
  Website Orders                             996
  Mobile Orders                              991
  Total Order Value                 ₹7,13,88,900
  Successful Payment Receipts       ₹6,00,80,800
  MySQL records reported loaded            8,352

Note: Order Value and Successful Payment Receipts are distinct measures.
Their difference should be explained using the reconciliation output,
not assumed to represent unpaid orders.

## Repository Contents

The final repository should include the Python scripts, source/cleaned
datasets as permitted, SQL scripts, reconciliation outputs, Power BI
report, architecture diagram, documentation and screenshots. Confirm the
actual folder and filenames in the repository.

## Team

-   Ushodaya Namala -- Team Lead / Python Data Processing
-   Jyosthna -- Database and SQL
-   Shreya -- Power BI Dashboard and Documentation

## Validation

See `ShopSphere_Testing_Validation_Report.docx` for KPI and dashboard
filter validation. Review the reconciliation report and database test
evidence before final submission.

## Setup Notes

1.  Clone or download this repository.
2.  Install the Python dependencies listed in the team's requirements
    file, if provided.
3.  Configure MySQL using the supplied SQL scripts.
4.  Load the cleaned datasets using the team's loading script.
5.  Open `ShopSphere_Dashboard.pbix` in Power BI Desktop and refresh
    data connections as required.

Update this README with the exact repository URL, folder paths,
dependency versions, script execution commands and database connection
configuration before submission. Do not commit passwords, tokens or
private credentials.

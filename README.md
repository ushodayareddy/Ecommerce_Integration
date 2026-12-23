# ShopSphere – E-Commerce Data Integration

## Day 03 – HCL Hackathon

### Project Overview

This project integrates e-commerce data from website and mobile
applications into a centralized data platform for business analysis,
order reconciliation and management reporting.

## Objectives

- Integrate multiple data sources.
- Identify and resolve data quality issues.
- Standardize customer and product identifiers.
- Prevent duplicate records.
- Implement incremental data processing.
- Build a centralized MySQL database.
- Perform business analysis using SQL.
- Identify payment and delivery discrepancies.
- Develop a Power BI management dashboard.

## Technology Stack

- Python
- Pandas
- NumPy
- OpenPyXL
- MySQL
- SQLite
- Power BI
- Git and GitHub

## System Architecture

```mermaid
flowchart TD
    A[Website Orders] --> C[Data Profiling]
    B[Mobile Orders] --> C
    D[Master and Transaction Data] --> C
    C --> E[Data Mapping]
    E --> F[Data Cleaning]
    F --> G[Unified Dataset]
    F --> H[Rejected Records]
    G --> I[MySQL Database]
    G --> J[Incremental Processing]
    I --> K[Business Analysis]
    I --> L[Order Reconciliation]
    K --> M[Power BI Dashboard]
    L --> M
```

## Execution Instructions

### 1. Clone the repository

    git clone https://github.com/ushodayareddy/Ecommerce_Integration.git
    cd Ecommerce_Integration

### 2. Create a virtual environment

    python3 -m venv .venv
    source .venv/bin/activate

### 3. Install dependencies

    pip install -r requirements.txt

### 4. Execute Python scripts

Run the following scripts in sequence from a fresh project copy.
Skip dataset generation to preserve existing input files.

    cd 03_Python_Scripts
    python 01_generate_datasets.py
    python 02_data_profiling.py
    python 03_data_mapping.py
    python 04_data_cleaning.py
    python 05_incremental_loading.py
    python 06_acceptance_testing.py
    cd ..

### 5. MySQL Integration

- Start the MySQL server.
- Execute the database schema SQL script.
- Configure local database credentials.
- Execute data_loading.py against a fresh database.
- Execute business analysis and reconciliation queries.
- Validate database records and exported reports.

## Project Results

| Metric                                 | Result |
| -------------------------------------- | -----: |
| Original Orders                        |  2,000 |
| Duplicate Orders Removed               |      2 |
| Rejected Orders                        |     11 |
| Valid Orders                           |  1,987 |
| Website Orders                         |    996 |
| Mobile Orders                          |    991 |
| Customers                              |    499 |
| Products                               |    100 |
| MySQL Records                          |  8,352 |
| Reconciliation Findings                |    138 |
| Acceptance and Validation Tests Passed |     12 |

## Business Analysis

| Metric                      | Amount (INR) |
| --------------------------- | -----------: |
| Website Order Value         |   35,959,200 |
| Mobile Order Value          |   35,429,700 |
| Total Order Value           |   71,388,900 |
| Successful Payment Receipts |   60,080,800 |

## Incremental Loading

Incremental processing was demonstrated using SQLite.
The test processed 65 incoming records and added 50 new orders.
Repeated execution preserved the final count of 2,037 orders.

The MySQL database contains the original 1,987 cleaned orders.

## Team Contributions

| Team Member         | Responsibility                                 |
| ------------------- | ---------------------------------------------- |
| Ushodaya Namala     | Team Lead, Python ETL, Integration and Testing |
| Gunda Jyothsna Sree | MySQL, SQL Analysis and Reconciliation         |
| Shreya              | Power BI Dashboard and Visualization           |

## Project Documentation

- [Daily Project Report](11_Documentation/Day03_Project_Report.md)
- [Reports](07_Reports/)
- [Execution Screenshots](08_Screenshots/)
- [Individual Contributions](10_Individual_Contributions/)
- [Testing Results](12_Testing/)

## Power BI Management Dashboard

The ShopSphere Power BI dashboard provides interactive analysis
of integrated website and mobile application transactions.

### Dashboard Features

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

### Interactive Filters

- Order Date
- Customer City
- Product Category
- Source System
- Order Status

### Dashboard Files

- [Power BI Dashboard](06_PowerBI/ShopSphere_Dashboard.pbix)
- [Dashboard Preview](08_Screenshots/70_Final_Dashboard.png)
- [Customer City Filter](08_Screenshots/63_Customer_City_Filter.png)
- [Sales Channel Filter](08_Screenshots/64_Sales_Channel_Filter.png)
- [Order Status Filter](08_Screenshots/65_Order_Status_Filter.png)
- [Category Filter](08_Screenshots/66_Product_Category_Filter.png)
- [Date Filter](08_Screenshots/67_Order_Date_Filter.png)

### Dashboard Preview

![ShopSphere Dashboard](08_Screenshots/70_Final_Dashboard.png)

### Architecture Diagram

![System Architecture](11_Documentation/ShopSphere_Architecture.png)

### Additional Documentation

- [Project Report](11_Documentation/ShopSphere_Project_Report.docx)
- [Testing and Validation Report](12_Testing/ShopSphere_Testing_Validation_Report.docx)
- [Individual Contributions](10_Individual_Contributions/)

### Dashboard Validation

| Metric                      | SQL Reference | Dashboard Display |
| --------------------------- | ------------: | ----------------: |
| Total Orders                |         1,987 |            1.987K |
| Website Orders              |           996 |               996 |
| Mobile Orders               |           991 |               991 |
| Total Order Value           |   ₹71,388,900 |               71M |
| Successful Payment Receipts |   ₹60,080,800 |               60M |

The displayed KPI values are consistent with SQL reference
values at the dashboard's displayed precision.

### Final Dashboard Enhancements

- Product Category Performance visualization added.
- Reconciliation Issues KPI displays 138 findings.
- Bangalore city filter displays 259 orders and 19 findings.
- Updated dashboard screenshots included.

### Final Dashboard Evidence

- [Updated City Filter](08_Screenshots/69_Updated_City_Filter.png)
- [Final Dashboard](08_Screenshots/70_Final_Dashboard.png)

## Conclusion

The project demonstrates a centralized e-commerce data integration
solution supporting data quality management, transactional analysis,
incremental processing and order reconciliation.

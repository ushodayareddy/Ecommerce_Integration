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

## Dashboard Status

Power BI dashboard development is currently in progress.
Final dashboard integration and validation are pending.

## Conclusion

The project demonstrates a centralized e-commerce data integration
solution supporting data quality management, transactional analysis,
incremental processing and order reconciliation.

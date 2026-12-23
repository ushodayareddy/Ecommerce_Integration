# Individual Contribution Report

## Day 03 – E-Commerce Data Integration Challenge

| Details      | Information                             |
| ------------ | --------------------------------------- |
| Student Name | Ushodaya Namala                         |
| Role         | Team Leader & Data Integration Engineer |
| Project      | ShopSphere E-Commerce Data Integration  |
| Date         | 23 December 2026                        |
| Team Size    | 3 Members                               |

## 1. Project Objective

The objective of this project is to combine website and mobile
application orders into a centralised data platform.

The project helps identify duplicate records, missing information,
incorrect payments and delivery inconsistencies.

The final solution supports business analysis and management reporting.

## 2. My Assigned Responsibilities

- Create and manage the GitHub repository.
- Organise the project folder structure.
- Configure the Python development environment.
- Generate synthetic datasets.
- Perform source data profiling.
- Implement customer and product mapping.
- Integrate website and mobile orders.
- Clean and transform datasets.
- Validate payment and delivery information.
- Generate data quality reports.
- Implement incremental data loading.
- Perform automated acceptance testing.
- Coordinate with team members.

## 3. Technologies Used

| Technology | Purpose                           |
| ---------- | --------------------------------- |
| Python     | Data processing and automation    |
| Pandas     | Data cleaning and transformation  |
| Faker      | Synthetic data generation         |
| OpenPyXL   | Automated Excel report generation |
| SQLite     | Incremental loading demonstration |
| Git        | Version control                   |
| GitHub     | Team collaboration                |
| VS Code    | Development environment           |

## 4. Technical Implementation

### 4.1 Dataset Generation

File: 01_generate_datasets.py

Since the original datasets were not provided, I generated
six synthetic datasets based on the project requirements.

I introduced realistic data quality problems to test the
data integration solution.

| Dataset        | Records |
| -------------- | ------: |
| Website Orders |   1,000 |
| Mobile Orders  |   1,000 |
| Customers      |     500 |
| Products       |     100 |
| Payments       |   1,950 |
| Deliveries     |   1,850 |
| Total          |   6,400 |

I also generated a separate product mapping file containing
100 product references.

### 4.2 Source Data Profiling

File: 02_data_profiling.py

I analysed all six datasets using Python and Pandas.

The following information was collected:

- Total records and columns.
- Column names and data types.
- Missing values.
- Duplicate records.
- Unique values.
- Invalid product and customer references.
- Relationships between datasets.

#### Profiling Results

| Metric                    | Result |
| ------------------------- | -----: |
| Total Records             |  6,400 |
| Missing Values            |    800 |
| Duplicate Rows            |      3 |
| Orders Without Payments   |     49 |
| Orders Without Deliveries |    148 |
| Payments Without Orders   |      1 |

The missing values included 796 delivery date-related
fields, many of which were expected for cancelled
and shipped orders.

Output: Source_Data_Profiling_Report.xlsx

### 4.3 Data Mapping and Integration

File: 03_data_mapping.py

I standardised the different column names used by website
and mobile application datasets.

I matched mobile customers using their mobile numbers
and mapped mobile product codes to central product IDs.

I also standardised date formats and calculated order amounts.

Order Amount = Quantity × Unit Price

I added a source_system column to identify the original
platform of each order.

#### Mapping Results

| Metric                  | Result |
| ----------------------- | -----: |
| Website Orders          |  1,000 |
| Mobile Orders           |  1,000 |
| Combined Records        |  2,000 |
| Unique Orders           |  1,998 |
| Duplicate Orders        |      2 |
| Customer Mapping Issues |      7 |
| Product Mapping Issues  |      2 |
| Invalid Dates           |      0 |
| Shared Mobile Numbers   |      1 |

Outputs:

- unified_orders_mapped.csv
- Data_Mapping_Report.xlsx

### 4.4 Data Cleaning and Transformation

File: 04_data_cleaning.py

I removed confirmed duplicate records and standardised
mobile numbers, dates, quantities and prices.

I identified records containing invalid references,
negative quantities and incorrect selling prices.

Problematic orders were stored separately for investigation
to prevent unnecessary data loss.

#### Cleaning Results

| Dataset    | Original | Excluded | Final |
| ---------- | -------: | -------: | ----: |
| Customers  |      500 |        1 |   499 |
| Products   |      100 |        0 |   100 |
| Orders     |    2,000 |       13 | 1,987 |
| Payments   |    1,950 |       11 | 1,939 |
| Deliveries |    1,850 |       10 | 1,840 |
| Total      |    6,400 |       35 | 6,365 |

#### Rejected Order Analysis

| Rejection Reason           | Count |
| -------------------------- | ----: |
| Customer Reference Issues  |     7 |
| Invalid Product References |     2 |
| Invalid Quantity           |     1 |
| Invalid Unit Price         |     1 |
| Total Rejected Orders      |    11 |

Two additional duplicate orders were removed.

#### Payment and Delivery Validation

| Issue                                     | Count |
| ----------------------------------------- | ----: |
| Orders Without Payments                   |    49 |
| Payments Without Orders                   |     1 |
| Payment Amount Mismatches                 |     5 |
| Cancelled Orders With Successful Payments |     1 |
| Orders Without Delivery Records           |   148 |
| Paid Orders Without Delivery Records      |    84 |
| Cancelled Orders Marked Delivered         |     1 |
| Invalid Delivery Dates                    |     0 |

These issue categories may overlap.

The original financial values were preserved for
further investigation and reconciliation.

Outputs:

- cleaned_customers.csv
- cleaned_products.csv
- cleaned_orders.csv
- cleaned_payments.csv
- cleaned_deliveries.csv
- rejected_records.csv
- Data_Quality_Report.xlsx

### 4.5 Incremental Data Loading

File: 05_incremental_loading.py

I implemented incremental loading using Python and SQLite.

The program checks incoming order IDs and performs three
different operations:

1. Insert new orders.
2. Update existing orders when information changes.
3. Skip unchanged orders.

I simulated an incoming batch containing 65 records.

#### Incremental Loading Results

| Metric                    | Count |
| ------------------------- | ----: |
| Existing Records          | 1,987 |
| Incoming Records          |    65 |
| New Records Inserted      |    50 |
| Existing Records Updated  |    10 |
| Unchanged Records Skipped |     5 |
| Final Records             | 2,037 |
| Duplicate Records         |     0 |

#### Idempotency Testing

I processed the same incoming batch again to verify
that duplicate records were prevented.

| Operation     | First Run | Second Run |
| ------------- | --------: | ---------: |
| Inserted      |        50 |          0 |
| Updated       |        10 |          0 |
| Skipped       |         5 |         65 |
| Final Records |     2,037 |      2,037 |

The repeated execution did not create additional duplicates.

The incremental loading demonstration was performed using
a separate SQLite database. The original cleaned datasets
remained unchanged.

Output: Incremental_Loading_Report_Run_01.xlsx

### 4.6 Automated Acceptance Testing

File: 06_acceptance_testing.py

I developed an automated testing program to validate
the project requirements.

The program compares expected results with actual
results and generates PASS or FAIL statuses.

#### Official Acceptance Tests

| Test ID | Test Case                                | Result |
| ------- | ---------------------------------------- | ------ |
| TC01    | Customer Matching                        | PASS   |
| TC02    | Product Mapping                          | PASS   |
| TC03    | Duplicate Order Prevention               | PASS   |
| TC04    | Payment Amount Mismatch                  | PASS   |
| TC05    | Paid Orders Without Delivery             | PASS   |
| TC06    | Cancelled Orders With Successful Payment | PASS   |
| TC07    | Incremental Data Loading                 | PASS   |

#### Additional Validation Tests

| Test ID | Test Case                     | Result |
| ------- | ----------------------------- | ------ |
| TC08    | Customer Reference Integrity  | PASS   |
| TC09    | Product Reference Integrity   | PASS   |
| TC10    | Quantity and Price Validation | PASS   |
| TC11    | Order Amount Calculation      | PASS   |
| TC12    | Record Count Reconciliation   | PASS   |

#### Final Testing Summary

| Metric                      | Result |
| --------------------------- | -----: |
| Total Test Cases            |     12 |
| Official Acceptance Tests   |      7 |
| Additional Validation Tests |      5 |
| Passed Tests                |     12 |
| Failed Tests                |      0 |
| Success Rate                |   100% |

All automated checks passed on the synthetic datasets
and the SQLite incremental loading demonstration.

Outputs:

- Acceptance_Test_Report.xlsx
- Validation_Results.csv

## 5. Challenges Faced and Solutions Implemented

### Challenge 1 – Unavailable Input Datasets

Problem:

The project requirements provided dataset structures
without actual input datasets.

Solution:

I generated six synthetic datasets using Python and Faker
according to the required column structures.

### Challenge 2 – Different Column Names

Problem:

Website and mobile platforms used different column names
for similar information.

Solution:

I created common column names and transformed both
datasets into a unified structure.

### Challenge 3 – Customer Identification

Problem:

Two customers shared the same mobile number, affecting
five mobile order records.

Solution:

I identified shared mobile numbers and marked affected
orders as ambiguous to prevent incorrect customer matching.

### Challenge 4 – Different Product Identifiers

Problem:

Website and mobile applications used different identifiers
for the same product.

Solution:

I created a product mapping table to connect mobile item
codes with central product IDs.

Example:

ITEM501 maps to PROD101.

### Challenge 5 – Duplicate Records

Problem:

Duplicate orders and customer records were present.

Solution:

I used Pandas duplicate detection and removal methods
and verified unique identifiers after cleaning.

### Challenge 6 – Incorrect Payment Amounts

Problem:

The calculated order amount was different from the
recorded payment amount.

Example:

- Order Amount: INR 5,000
- Payment Amount: INR 4,500
- Difference: INR 500

Solution:

I compared order and payment amounts and generated
a separate payment mismatch report.

### Challenge 7 – Missing Delivery Information

Problem:

Some successfully paid orders had no delivery records.

Solution:

I compared successful payment references with delivery
references and generated a missing delivery report.

### Challenge 8 – Repeated Data Loading

Problem:

Processing the same incoming records multiple times
could create duplicate database records.

Solution:

I implemented incremental loading and performed
idempotency testing using SQLite.

### Challenge 9 – Excel Temporary Files

Problem:

Microsoft Excel generated temporary files that appeared
as untracked files in Git.

Solution:

I updated the .gitignore file to exclude temporary
Excel files.

### Challenge 10 – Terminal Formatting

Problem:

Unwanted newline characters appeared in the terminal output.

Solution:

I corrected the Python newline formatting and executed
the profiling program again.

## 6. Individual GitHub Contributions

All the following commits were recorded on 23 December 2026.

| Commit ID | Contribution                                |
| --------- | ------------------------------------------- |
| 53c30a9   | Initial project setup and folder structure  |
| 3fc065c   | Python environment and dependencies         |
| 1fa2513   | Synthetic dataset generation                |
| 349ab72   | Source data profiling and Excel report      |
| 03e1675   | Temporary Excel file exclusion              |
| 88c87b8   | Customer and product mapping                |
| 58bb1ce   | Data cleaning and quality reporting         |
| 21c5521   | Incremental loading and idempotency testing |
| 47a47ba   | Automated acceptance testing                |

The original commit history is available in
Ushodaya_Git_History.txt.

## 7. Team Work Distribution

| Team Member     | Assigned Responsibility                                    |
| --------------- | ---------------------------------------------------------- |
| Ushodaya Namala | Team leadership, Python, integration, cleaning and testing |
| Jyosthna        | MySQL database, SQL analysis and reconciliation            |
| Shreya          | Power BI dashboard and project documentation               |

## 8. Learning Outcomes

Through this project, I gained practical experience in:

- Python programming.
- Pandas data processing.
- Data profiling and quality analysis.
- Data mapping and integration.
- Customer and product identification.
- Data cleaning and transformation.
- Payment and delivery reconciliation.
- Incremental data loading.
- Automated acceptance testing.
- Excel report automation.
- Git and GitHub collaboration.
- Team coordination and project management.

## 9. Scope and Limitations

- The datasets were synthetically generated.
- Incremental loading was demonstrated using SQLite.
- The automated test results apply to the implemented
  Python processing and SQLite demonstration.
- Final MySQL integration and Power BI dashboard
  verification require team-level testing.

## 10. Conclusion

I completed the assigned Python data integration,
cleaning, transformation and automated testing tasks.

The implementation processed 6,400 synthetic records,
integrated 2,000 website and mobile order records and
produced 1,987 valid orders.

I also implemented incremental loading and successfully
executed twelve automated validation tests.

The cleaned datasets and generated reports were prepared
for central database development and business analysis.

---

**Prepared by:** Ushodaya Namala

**Role:** Team Leader and Data Integration Engineer

**Project:** Day 03 – E-Commerce Data Integration Challenge

**GitHub Repository:**
https://github.com/ushodayareddy/Ecommerce_Integration

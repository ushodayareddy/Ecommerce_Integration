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
- [Dashboard Preview](08_Screenshots/68_Final_Dashboard.png)
- [Customer City Filter](08_Screenshots/63_Customer_City_Filter.png)
- [Sales Channel Filter](08_Screenshots/64_Sales_Channel_Filter.png)
- [Order Status Filter](08_Screenshots/65_Order_Status_Filter.png)
- [Category Filter](08_Screenshots/66_Product_Category_Filter.png)
- [Date Filter](08_Screenshots/67_Order_Date_Filter.png)

### Dashboard Preview

![ShopSphere Dashboard](08_Screenshots/68_Final_Dashboard.png)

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

Final dashboard enhancements and validation are pending.

SCHEMA_DESCRIPTION = """
You can query two MySQL databases. Always use database-qualified table names.

Table: sales_db.sales (one row per order line)
- row_id INT, order_id VARCHAR, order_date DATE, ship_date DATE
- ship_mode VARCHAR, shipping_days INT
- customer_id VARCHAR, customer_name VARCHAR, segment VARCHAR
- country VARCHAR, state VARCHAR, region VARCHAR
- category VARCHAR, sub_category VARCHAR, product_name VARCHAR
- sales DECIMAL, quantity INT, discount DECIMAL, profit DECIMAL
- profit_margin DECIMAL
- order_year INT, order_month INT, month_name VARCHAR
- Average order value means SUM(sales) / COUNT(DISTINCT order_id), not AVG(sales). A row is an order line, not an order.
Notes:
- discount is a fraction (0.20 means 20%).
- profit_margin is a fraction (0.2233 means 22.33%). profit_margin = profit / sales.
- For "per month" or "per year" questions use order_year and order_month.
- month_name values are 3-letter abbreviations: 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'. For ordering by month use order_month, not month_name.
- Data covers order_year 2022 to 2025 only. "Latest year" or "last year" means 2025.

Table: hr_analytics.hr_clean (one row per employee)
- employee_id VARCHAR, age INT, gender VARCHAR
- department VARCHAR, job_role VARCHAR, education VARCHAR
- monthly_income INT, overtime VARCHAR
- job_satisfaction INT, performance_rating INT
- distance_from_home INT, total_working_years INT, years_at_company INT
- attrition VARCHAR, attrition_flag INT
- age_group VARCHAR, tenure_group VARCHAR
Notes:
- attrition_flag is 1 if the employee left, else 0.
  Attrition rate = AVG(attrition_flag) * 100.

The two tables are not related. Do not join them.
"""
from src.db import run_query

print(run_query("SELECT COUNT(*) AS total FROM sales_db.sales"))
print(run_query("SELECT COUNT(*) AS total FROM hr_analytics.hr_clean"))
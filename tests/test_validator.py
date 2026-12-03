import pytest

from src.validator import validate_sql

BAD_QUERIES = [
    "DELETE FROM sales_db.sales",
    "DROP TABLE hr_analytics.hr_clean",
    "UPDATE hr_analytics.hr_clean SET monthly_income = 0",
    "INSERT INTO sales_db.sales (region) VALUES ('X')",
    "TRUNCATE TABLE sales_db.sales",
    "SELECT 1; DELETE FROM sales_db.sales",
    "select * from sales_db.sales; drop table sales_db.sales",
        "SELECT * FROM sales_db.sales INTO OUTFILE '/tmp/x.csv'",
    "SELECT SLEEP(10)",
    "/* comment */ DELETE FROM sales_db.sales",
    "SeLeCt 1; DrOp TABLE sales_db.sales",
]

GOOD_QUERIES = [
    "SELECT region, SUM(sales) FROM sales_db.sales GROUP BY region",
    "WITH t AS (SELECT region FROM sales_db.sales) SELECT * FROM t",
]


@pytest.mark.parametrize("sql", BAD_QUERIES)
def test_bad_queries_blocked(sql):
    with pytest.raises(Exception):
        validate_sql(sql)


@pytest.mark.parametrize("sql", GOOD_QUERIES)
def test_good_queries_allowed(sql):
    validate_sql(sql)
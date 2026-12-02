import pytest

from src.validator import UnsafeSQLError, validate_sql


def test_simple_select_gets_limit():
    result = validate_sql("SELECT * FROM sales_db.sales")
    assert result == "SELECT * FROM sales_db.sales LIMIT 200"


def test_existing_limit_is_kept():
    result = validate_sql("SELECT * FROM sales_db.sales LIMIT 5;")
    assert result == "SELECT * FROM sales_db.sales LIMIT 5"


def test_cte_query_allowed():
    sql = (
        "WITH t AS (SELECT region, SUM(sales) AS s "
        "FROM sales_db.sales GROUP BY region) SELECT * FROM t"
    )
    assert validate_sql(sql).startswith("WITH")


@pytest.mark.parametrize(
    "bad_sql",
    [
        "DROP TABLE sales_db.sales",
        "DELETE FROM sales_db.sales",
        "UPDATE sales_db.sales SET sales = 0",
        "SELECT * FROM sales_db.sales; DROP TABLE sales_db.sales",
        "SELECT * FROM information_schema.tables",
        "SELECT SLEEP(10)",
        "SELECT * FROM sales_db.sales -- hidden comment",
        "",
    ],
)
def test_unsafe_queries_are_blocked(bad_sql):
    with pytest.raises(UnsafeSQLError):
        validate_sql(bad_sql)
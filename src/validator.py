import re

FORBIDDEN_KEYWORDS = [
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "outfile", "dumpfile", "sleep", "benchmark",
    "lock", "rename",
]
FORBIDDEN_SCHEMAS = ["information_schema", "mysql", "performance_schema", "sys"]


class UnsafeSQLError(ValueError):
    """Raised when a generated SQL query is not safe to run."""


def validate_sql(sql, default_limit=200):
    if not sql or not sql.strip():
        raise UnsafeSQLError("Empty query.")

    cleaned = sql.strip()
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].rstrip()

    if ";" in cleaned:
        raise UnsafeSQLError("Multiple statements are not allowed.")
    if "--" in cleaned or "/*" in cleaned or "#" in cleaned:
        raise UnsafeSQLError("SQL comments are not allowed.")

    lowered = cleaned.lower()
    if not (lowered.startswith("select") or lowered.startswith("with")):
        raise UnsafeSQLError("Only SELECT queries are allowed.")

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", lowered):
            raise UnsafeSQLError(f"Forbidden keyword: {keyword}")
    for schema in FORBIDDEN_SCHEMAS:
        if re.search(rf"\b{schema}\b", lowered):
            raise UnsafeSQLError(f"Access to {schema} is not allowed.")

    if not re.search(r"\blimit\b", lowered):
        cleaned += f" LIMIT {default_limit}"

    return cleaned
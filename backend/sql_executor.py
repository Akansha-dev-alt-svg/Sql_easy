from __future__ import annotations

import re

from .database import get_connection


BLOCKED_SQL_PATTERN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|truncate|attach|pragma)\b",
    re.IGNORECASE,
)


class SQLExecutionError(Exception):
    pass


def validate_select_query(sql: str) -> str:
    normalized_sql = sql.strip().rstrip(";")

    if not normalized_sql:
        raise SQLExecutionError("SQL query cannot be empty.")

    if ";" in normalized_sql:
        raise SQLExecutionError("Only a single SELECT statement is allowed.")

    if not normalized_sql.lower().startswith("select"):
        raise SQLExecutionError("Only SELECT queries can be executed.")

    if BLOCKED_SQL_PATTERN.search(normalized_sql):
        raise SQLExecutionError("Unsafe SQL detected. Only SELECT queries are allowed.")

    return normalized_sql


def execute_select_query(sql: str) -> tuple[list[str], list[dict]]:
    safe_sql = validate_select_query(sql)

    try:
        with get_connection() as connection:
            cursor = connection.execute(safe_sql)
            rows = [dict(row) for row in cursor.fetchall()]
            columns = [description[0] for description in cursor.description or []]
            return columns, rows
    except Exception as exc:  # noqa: BLE001
        raise SQLExecutionError(str(exc)) from exc

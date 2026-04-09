from __future__ import annotations

import json
import os
import re
from urllib import error, request


def explain_sql(sql: str) -> str:
    ai_explanation = try_openai_explanation(sql) or try_gemini_explanation(sql)
    if ai_explanation:
        return ai_explanation

    return explain_sql_with_rules(sql)


def try_openai_explanation(sql: str) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    payload = {
        "model": os.getenv("OPENAI_SQL_MODEL", "gpt-4o-mini"),
        "messages": [
            {
                "role": "system",
                "content": "Explain SQL in one or two concise sentences for a business user.",
            },
            {"role": "user", "content": sql},
        ],
        "temperature": 0.2,
    }

    try:
        http_request = request.Request(
            url="https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        with request.urlopen(http_request, timeout=20) as response:
            body = json.loads(response.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"].strip()
    except (error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
        return None


def try_gemini_explanation(sql: str) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"Explain this SQL in one or two concise sentences:\n{sql}"},
                ]
            }
        ]
    }

    try:
        http_request = request.Request(
            url=(
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-1.5-flash:generateContent?key={api_key}"
            ),
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with request.urlopen(http_request, timeout=20) as response:
            body = json.loads(response.read().decode("utf-8"))
            return body["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
        return None


def explain_sql_with_rules(sql: str) -> str:
    explanation_parts: list[str] = []
    normalized_sql = sql.lower()

    if "group by" in normalized_sql:
        group_match = re.search(r"group by\s+(.+?)(?:order by|limit|$)", normalized_sql, re.DOTALL)
        if group_match:
            grouped_fields = re.sub(r"\s+", " ", group_match.group(1)).strip()
            explanation_parts.append(f"This query groups records by {grouped_fields}.")

    if "sum(" in normalized_sql:
        explanation_parts.append("It calculates totals using aggregated sums.")

    if "count(" in normalized_sql:
        explanation_parts.append("It also counts matching records.")

    if "join" in normalized_sql:
        explanation_parts.append("It combines data across related tables before returning the result.")

    if "order by" in normalized_sql:
        explanation_parts.append("The output is sorted so the most important rows appear first.")

    if "where" in normalized_sql and "order_date" in normalized_sql:
        explanation_parts.append("A date filter narrows the results to a specific order period.")

    if not explanation_parts:
        explanation_parts.append("This query reads data from the database and returns the matching rows.")

    return " ".join(explanation_parts[:3])

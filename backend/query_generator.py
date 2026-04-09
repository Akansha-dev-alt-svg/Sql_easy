from __future__ import annotations

import json
import os
import re
from datetime import date, timedelta
from typing import Callable
from urllib import error, request

from .sql_executor import validate_select_query


SCHEMA_CONTEXT = """
Database schema:
- customers(id, name, city, signup_date)
- products(id, name, category, price)
- orders(id, customer_id, product_id, quantity, order_date)
- payments(id, order_id, payment_method, amount, payment_date)

Relationship notes:
- orders.customer_id -> customers.id
- orders.product_id -> products.id
- payments.order_id -> orders.id
""".strip()

TABLE_KEYWORDS = {
    "customers": ["customer", "customers", "client", "clients"],
    "products": ["product", "products", "item", "items"],
    "orders": ["order", "orders", "purchase", "purchases"],
    "payments": ["payment", "payments", "paid", "transaction", "transactions"],
}

KNOWN_CITIES = [
    "Mumbai",
    "Delhi",
    "Bengaluru",
    "Pune",
    "Hyderabad",
    "Chennai",
    "Kolkata",
    "Jaipur",
]

KNOWN_CATEGORIES = [
    "Software",
    "Analytics",
    "Marketing",
    "Operations",
    "Customer Success",
    "Finance",
    "HR",
]

KNOWN_PAYMENT_METHODS = [
    "Credit Card",
    "Debit Card",
    "UPI",
    "Bank Transfer",
    "Wallet",
]


class SQLGenerationError(Exception):
    pass


def generate_sql(question: str) -> str:
    cleaned_question = normalize_question(question)

    ai_sql = try_ai_generation(cleaned_question)
    if ai_sql:
        return validate_generated_sql(ai_sql)

    rule_sql = generate_sql_from_rules(cleaned_question)
    return validate_generated_sql(rule_sql)


def normalize_question(question: str) -> str:
    return re.sub(r"\s+", " ", question).strip().lower()


def validate_generated_sql(sql: str) -> str:
    try:
        return validate_select_query(sql)
    except Exception as exc:  # noqa: BLE001
        raise SQLGenerationError(
            "Unable to generate a valid query. Please rephrase your question."
        ) from exc


def try_ai_generation(question: str) -> str | None:
    generators: list[Callable[[str], str | None]] = [try_openai_generation, try_gemini_generation]

    for generator in generators:
        sql = generator(question)
        if sql:
            return sql

    return None


def try_openai_generation(question: str) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    payload = {
        "model": os.getenv("OPENAI_SQL_MODEL", "gpt-4o-mini"),
        "messages": [
            {
                "role": "system",
                "content": (
                    "You convert business questions into a single SQLite SELECT query. "
                    "Return only SQL with no markdown or commentary.\n"
                    f"{SCHEMA_CONTEXT}"
                ),
            },
            {"role": "user", "content": question},
        ],
        "temperature": 0.1,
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
            return strip_code_fences(body["choices"][0]["message"]["content"])
    except (error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
        return None


def try_gemini_generation(question: str) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    prompt = (
        "Convert the question into one SQLite SELECT statement. "
        "Return only SQL.\n"
        f"{SCHEMA_CONTEXT}\n"
        f"Question: {question}"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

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
            return strip_code_fences(body["candidates"][0]["content"]["parts"][0]["text"])
    except (error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
        return None


def strip_code_fences(text: str) -> str:
    return re.sub(r"^```(?:sql)?|```$", "", text.strip(), flags=re.IGNORECASE).strip()


def generate_sql_from_rules(question: str) -> str:
    limit = extract_limit(question)

    if asks_for_top_customers_by_spending(question):
        return f"""
            SELECT c.name AS customer_name,
                   c.city,
                   ROUND(SUM(p.amount), 2) AS total_spent
            FROM customers c
            JOIN orders o ON o.customer_id = c.id
            JOIN payments p ON p.order_id = o.id
            GROUP BY c.id, c.name, c.city
            ORDER BY total_spent DESC
            LIMIT {limit or 5}
        """

    if asks_for_revenue_by_product(question):
        return """
            SELECT pr.name AS product_name,
                   pr.category,
                   SUM(o.quantity) AS units_sold,
                   ROUND(SUM(o.quantity * pr.price), 2) AS total_revenue
            FROM orders o
            JOIN products pr ON pr.id = o.product_id
            GROUP BY pr.id, pr.name, pr.category
            ORDER BY total_revenue DESC
        """

    if asks_for_orders_or_revenue_by_city(question):
        return """
            SELECT c.city,
                   COUNT(o.id) AS order_count,
                   ROUND(SUM(o.quantity * pr.price), 2) AS total_revenue
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            JOIN products pr ON pr.id = o.product_id
            GROUP BY c.city
            ORDER BY order_count DESC, total_revenue DESC
        """

    if asks_for_top_products(question):
        return f"""
            SELECT pr.name AS product_name,
                   pr.category,
                   SUM(o.quantity) AS total_units_sold
            FROM orders o
            JOIN products pr ON pr.id = o.product_id
            GROUP BY pr.id, pr.name, pr.category
            ORDER BY total_units_sold DESC
            LIMIT {limit or 1}
        """

    if asks_for_payment_method_summary(question):
        return """
            SELECT p.payment_method,
                   COUNT(p.id) AS payment_count,
                   ROUND(SUM(p.amount), 2) AS total_revenue
            FROM payments p
            GROUP BY p.payment_method
            ORDER BY total_revenue DESC
        """

    if asks_for_last_month_top_products(question):
        last_month_start, current_month_start = get_last_month_date_bounds()
        return f"""
            SELECT pr.name AS product_name,
                   pr.category,
                   SUM(o.quantity) AS units_sold,
                   ROUND(SUM(o.quantity * pr.price), 2) AS revenue
            FROM orders o
            JOIN products pr ON pr.id = o.product_id
            WHERE o.order_date >= '{last_month_start}'
              AND o.order_date < '{current_month_start}'
            GROUP BY pr.id, pr.name, pr.category
            ORDER BY units_sold DESC, revenue DESC
            LIMIT {limit or 5}
        """

    if asks_for_customers_by_city(question):
        return """
            SELECT city,
                   COUNT(id) AS customer_count
            FROM customers
            GROUP BY city
            ORDER BY customer_count DESC, city ASC
        """

    if asks_for_total_revenue(question):
        return """
            SELECT ROUND(SUM(amount), 2) AS total_revenue
            FROM payments
        """

    generic_sql = try_generic_rule_generation(question, limit)
    if generic_sql:
        return generic_sql

    raise SQLGenerationError(build_rule_mode_error_message())


def has_keywords(question: str, keywords: list[str]) -> bool:
    return all(keyword in question for keyword in keywords)


def contains_any(question: str, keywords: list[str]) -> bool:
    return any(keyword in question for keyword in keywords)


def asks_for_top(question: str) -> bool:
    return contains_any(question, ["top", "highest", "best", "most popular", "best selling"])


def asks_for_listing(question: str) -> bool:
    return contains_any(
        question,
        ["show", "list", "display", "give me", "what are", "which are", "all "],
    )


def asks_for_count(question: str) -> bool:
    return contains_any(question, ["count", "how many", "number of", "total number"])


def asks_for_average(question: str) -> bool:
    return contains_any(question, ["average", "avg", "mean"])


def asks_for_revenue(question: str) -> bool:
    return contains_any(question, ["revenue", "sales", "spending", "spent"])


def mentions_table(question: str, table_name: str) -> bool:
    return contains_any(question, TABLE_KEYWORDS[table_name])


def mentions_dimension(question: str, dimension: str) -> bool:
    dimension_keywords = {
        "city": ["city", "cities"],
        "category": ["category", "categories"],
        "payment_method": ["payment method", "payment methods", "payment type"],
        "customer": ["customer", "customers", "client", "clients"],
        "product": ["product", "products", "item", "items"],
        "month": ["month", "monthly"],
    }
    return contains_any(question, dimension_keywords[dimension])


def asks_for_top_customers_by_spending(question: str) -> bool:
    return mentions_dimension(question, "customer") and asks_for_top(question) and asks_for_revenue(question)


def asks_for_revenue_by_product(question: str) -> bool:
    return asks_for_revenue(question) and mentions_dimension(question, "product")


def asks_for_orders_or_revenue_by_city(question: str) -> bool:
    return mentions_dimension(question, "city") and (
        contains_any(question, ["orders", "order", "per city"]) or asks_for_revenue(question)
    )


def asks_for_top_products(question: str) -> bool:
    return mentions_dimension(question, "product") and (
        asks_for_top(question)
        or contains_any(question, ["popular product", "selling product", "units sold"])
    )


def asks_for_payment_method_summary(question: str) -> bool:
    return mentions_dimension(question, "payment_method") and (
        asks_for_revenue(question)
        or asks_for_count(question)
        or asks_for_listing(question)
    )


def asks_for_last_month_top_products(question: str) -> bool:
    return contains_any(question, ["last month"]) and mentions_dimension(question, "product")


def asks_for_customers_by_city(question: str) -> bool:
    return mentions_table(question, "customers") and mentions_dimension(question, "city")


def asks_for_total_revenue(question: str) -> bool:
    return "total" in question and asks_for_revenue(question)


def try_generic_rule_generation(question: str, limit: int | None) -> str | None:
    city = extract_known_value(question, KNOWN_CITIES)
    category = extract_known_value(question, KNOWN_CATEGORIES)
    payment_method = extract_known_value(question, KNOWN_PAYMENT_METHODS)

    if mentions_table(question, "customers"):
        if asks_for_count(question):
            if mentions_dimension(question, "city"):
                return """
                    SELECT city,
                           COUNT(id) AS customer_count
                    FROM customers
                    GROUP BY city
                    ORDER BY customer_count DESC, city ASC
                """
            return "SELECT COUNT(*) AS customer_count FROM customers"

        if asks_for_listing(question):
            if city:
                return f"""
                    SELECT id, name, city, signup_date
                    FROM customers
                    WHERE city = '{city}'
                    ORDER BY signup_date DESC, name ASC
                """
            return f"""
                SELECT id, name, city, signup_date
                FROM customers
                ORDER BY signup_date DESC, name ASC
                LIMIT {limit or 25}
            """

    if mentions_table(question, "products"):
        if asks_for_average(question) and contains_any(question, ["price", "pricing", "cost"]):
            if mentions_dimension(question, "category"):
                return """
                    SELECT category,
                           ROUND(AVG(price), 2) AS average_price
                    FROM products
                    GROUP BY category
                    ORDER BY average_price DESC, category ASC
                """
            return "SELECT ROUND(AVG(price), 2) AS average_price FROM products"

        if asks_for_count(question):
            if mentions_dimension(question, "category"):
                return """
                    SELECT category,
                           COUNT(id) AS product_count
                    FROM products
                    GROUP BY category
                    ORDER BY product_count DESC, category ASC
                """
            return "SELECT COUNT(*) AS product_count FROM products"

        if asks_for_listing(question):
            if category:
                return f"""
                    SELECT id, name, category, price
                    FROM products
                    WHERE category = '{category}'
                    ORDER BY price DESC, name ASC
                    LIMIT {limit or 25}
                """
            return f"""
                SELECT id, name, category, price
                FROM products
                ORDER BY price DESC, name ASC
                LIMIT {limit or 25}
            """

    if mentions_table(question, "orders"):
        if asks_for_count(question):
            if mentions_dimension(question, "customer"):
                return f"""
                    SELECT c.name AS customer_name,
                           COUNT(o.id) AS order_count
                    FROM orders o
                    JOIN customers c ON c.id = o.customer_id
                    GROUP BY c.id, c.name
                    ORDER BY order_count DESC, customer_name ASC
                    LIMIT {limit or 10}
                """
            if mentions_dimension(question, "month"):
                return """
                    SELECT strftime('%Y-%m', order_date) AS order_month,
                           COUNT(id) AS order_count
                    FROM orders
                    GROUP BY strftime('%Y-%m', order_date)
                    ORDER BY order_month ASC
                """
            return "SELECT COUNT(*) AS order_count FROM orders"

        if asks_for_average(question) and contains_any(question, ["quantity", "qty", "items"]):
            return "SELECT ROUND(AVG(quantity), 2) AS average_quantity FROM orders"

        if asks_for_listing(question):
            return f"""
                SELECT o.id,
                       c.name AS customer_name,
                       pr.name AS product_name,
                       o.quantity,
                       o.order_date
                FROM orders o
                JOIN customers c ON c.id = o.customer_id
                JOIN products pr ON pr.id = o.product_id
                ORDER BY o.order_date DESC, o.id DESC
                LIMIT {limit or 25}
            """

    if mentions_table(question, "payments"):
        if asks_for_count(question):
            if mentions_dimension(question, "payment_method"):
                return """
                    SELECT payment_method,
                           COUNT(id) AS payment_count
                    FROM payments
                    GROUP BY payment_method
                    ORDER BY payment_count DESC, payment_method ASC
                """
            return "SELECT COUNT(*) AS payment_count FROM payments"

        if asks_for_average(question) and contains_any(question, ["amount", "payment", "paid"]):
            if mentions_dimension(question, "payment_method"):
                return """
                    SELECT payment_method,
                           ROUND(AVG(amount), 2) AS average_payment_amount
                    FROM payments
                    GROUP BY payment_method
                    ORDER BY average_payment_amount DESC, payment_method ASC
                """
            return "SELECT ROUND(AVG(amount), 2) AS average_payment_amount FROM payments"

        if asks_for_listing(question):
            if payment_method:
                return f"""
                    SELECT id, order_id, payment_method, amount, payment_date
                    FROM payments
                    WHERE payment_method = '{payment_method}'
                    ORDER BY payment_date DESC, id DESC
                    LIMIT {limit or 25}
                """
            return f"""
                SELECT id, order_id, payment_method, amount, payment_date
                FROM payments
                ORDER BY payment_date DESC, id DESC
                LIMIT {limit or 25}
            """

    if mentions_dimension(question, "category") and asks_for_revenue(question):
        return """
            SELECT pr.category,
                   ROUND(SUM(o.quantity * pr.price), 2) AS total_revenue
            FROM orders o
            JOIN products pr ON pr.id = o.product_id
            GROUP BY pr.category
            ORDER BY total_revenue DESC, pr.category ASC
        """

    if mentions_dimension(question, "customer") and asks_for_revenue(question):
        return f"""
            SELECT c.name AS customer_name,
                   c.city,
                   ROUND(SUM(p.amount), 2) AS total_revenue
            FROM payments p
            JOIN orders o ON o.id = p.order_id
            JOIN customers c ON c.id = o.customer_id
            GROUP BY c.id, c.name, c.city
            ORDER BY total_revenue DESC, customer_name ASC
            LIMIT {limit or 10}
        """

    if mentions_dimension(question, "month") and asks_for_revenue(question):
        return """
            SELECT strftime('%Y-%m', payment_date) AS payment_month,
                   ROUND(SUM(amount), 2) AS total_revenue
            FROM payments
            GROUP BY strftime('%Y-%m', payment_date)
            ORDER BY payment_month ASC
        """

    return None


def extract_limit(question: str) -> int | None:
    match = re.search(r"\btop\s+(\d+)\b", question)
    if match:
        return max(1, min(50, int(match.group(1))))
    return None


def extract_known_value(question: str, values: list[str]) -> str | None:
    for value in values:
        if value.lower() in question:
            return value
    return None


def build_rule_mode_error_message() -> str:
    return (
        "Unable to generate a valid query in rule-based mode. "
        "Try asking about customers, products, orders, payments, revenue, city, category, "
        "or payment method, or configure OPENAI_API_KEY / GEMINI_API_KEY for broader support."
    )


def get_last_month_date_bounds() -> tuple[date, date]:
    today = date.today().replace(day=1)
    last_month_end = today
    last_month_start = (today - timedelta(days=1)).replace(day=1)
    return last_month_start, last_month_end

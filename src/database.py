"""SQLite Relational Database Management System (DBMS) layer for RetailMind AI."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

import pandas as pd

from src.config import APP_CONFIG


def _db_path(override: Path | str | None = None) -> Path:
    path = Path(override) if override is not None else APP_CONFIG.database_path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def get_connection(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection configured with row factory and foreign keys."""
    conn = sqlite3.connect(str(_db_path(db_path)), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    brand TEXT NOT NULL,
    base_price REAL NOT NULL,
    current_price REAL NOT NULL,
    cost_price REAL NOT NULL DEFAULT 0,
    rating REAL NOT NULL,
    reviews_count INTEGER NOT NULL,
    stock INTEGER NOT NULL,
    is_essential INTEGER NOT NULL DEFAULT 0,
    tags TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    units_sold_30d INTEGER NOT NULL DEFAULT 0,
    competitor_price REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    loyalty_tier TEXT NOT NULL,
    preferred_category TEXT NOT NULL,
    budget REAL NOT NULL,
    city TEXT NOT NULL DEFAULT '',
    signup_date TEXT NOT NULL DEFAULT '',
    total_orders INTEGER NOT NULL DEFAULT 0,
    lifetime_spend REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    product_id TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    total_amount REAL NOT NULL,
    status TEXT NOT NULL,
    tracking_number TEXT NOT NULL,
    carrier TEXT NOT NULL,
    order_date TEXT NOT NULL,
    estimated_delivery TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    total_amount REAL NOT NULL,
    payment_method TEXT NOT NULL,
    device_type TEXT NOT NULL,
    transaction_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS interactions (
    interaction_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    rating_given REAL,
    timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pricing_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    base_price REAL NOT NULL,
    suggested_price REAL NOT NULL,
    price_diff_pct REAL NOT NULL,
    demand_signal REAL NOT NULL,
    stock_units INTEGER NOT NULL,
    competitor_price REAL NOT NULL,
    is_essential INTEGER NOT NULL,
    bounded_flag INTEGER NOT NULL,
    bounded_reason TEXT NOT NULL DEFAULT '',
    explanation TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    user_message TEXT NOT NULL,
    detected_intent TEXT NOT NULL,
    bot_reply TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    order_id TEXT NOT NULL DEFAULT '',
    issue_category TEXT NOT NULL,
    priority TEXT NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open',
    created_at TEXT NOT NULL
);
"""


def init_db(db_path: Path | str | None = None, auto_seed: bool | None = None) -> None:
    """Create schema tables and optionally seed synthetic demo data when empty."""
    resolved = _db_path(db_path)
    with get_connection(resolved) as conn:
        conn.executescript(SCHEMA_SQL)
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    should_seed = APP_CONFIG.auto_seed_demo_data if auto_seed is None else auto_seed
    if count == 0 and should_seed:
        from src.generate_demo_data import seed_database

        seed_database(db_path=resolved)


def _read_table(table_name: str, db_path: Path | str | None = None) -> pd.DataFrame:
    with get_connection(db_path) as conn:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", conn)


def load_products_df(db_path: Path | str | None = None) -> pd.DataFrame:
    return _read_table("products", db_path)


def load_customers_df(db_path: Path | str | None = None) -> pd.DataFrame:
    return _read_table("customers", db_path)


def load_orders_df(db_path: Path | str | None = None) -> pd.DataFrame:
    return _read_table("orders", db_path)


def load_transactions_df(db_path: Path | str | None = None) -> pd.DataFrame:
    return _read_table("transactions", db_path)


def load_interactions_df(db_path: Path | str | None = None) -> pd.DataFrame:
    return _read_table("interactions", db_path)


def get_order_by_id(order_id: str, db_path: Path | str | None = None) -> dict[str, Any] | None:
    """Look up a single order by case-insensitive order ID."""
    clean_id = order_id.strip().upper()
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE UPPER(order_id) = ?",
            (clean_id,),
        ).fetchone()
    return dict(row) if row else None


def get_orders_by_customer(customer_query: str, db_path: Path | str | None = None) -> list[dict[str, Any]]:
    """Find recent orders matching a customer ID or name substring."""
    q = f"%{customer_query.strip()}%"
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT o.* FROM orders o
            LEFT JOIN customers c ON o.customer_id = c.customer_id
            WHERE UPPER(o.customer_id) LIKE UPPER(?)
               OR LOWER(o.customer_name) LIKE LOWER(?)
               OR LOWER(c.email) LIKE LOWER(?)
            ORDER BY o.order_date DESC
            LIMIT 5
            """,
            (q, q, q),
        ).fetchall()
    return [dict(r) for r in rows]


def search_products(
    query: str,
    limit: int = 5,
    db_path: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Search products across name, category, brand, tags, and description."""
    tokens = [t.strip() for t in query.lower().split() if len(t.strip()) >= 2]
    if not tokens:
        return []
    df = load_products_df(db_path)
    if df.empty:
        return []

    haystack = (
        df["name"].fillna("")
        + " "
        + df["category"].fillna("")
        + " "
        + df["brand"].fillna("")
        + " "
        + df["tags"].fillna("")
        + " "
        + df["description"].fillna("")
    ).str.lower()

    scores = pd.Series(0, index=df.index, dtype=int)
    for tok in tokens:
        scores += haystack.str.contains(tok, regex=False).astype(int)

    matched = df[scores > 0].copy()
    if matched.empty:
        return []
    matched["_match_score"] = scores[scores > 0]
    matched = matched.sort_values(
        by=["_match_score", "rating", "reviews_count"],
        ascending=[False, False, False],
    ).head(limit)
    return matched.drop(columns=["_match_score"]).to_dict(orient="records")


def log_pricing_event(
    product_id: str,
    base_price: float,
    suggested_price: float,
    price_diff_pct: float,
    demand_signal: float,
    stock_units: int,
    competitor_price: float,
    is_essential: bool,
    bounded_flag: bool,
    bounded_reason: str,
    explanation: str,
    db_path: Path | str | None = None,
) -> None:
    """Persist a dynamic pricing calculation to the audit log."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO pricing_logs (
                product_id, base_price, suggested_price, price_diff_pct,
                demand_signal, stock_units, competitor_price, is_essential,
                bounded_flag, bounded_reason, explanation, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                product_id,
                round(float(base_price), 2),
                round(float(suggested_price), 2),
                round(float(price_diff_pct), 2),
                round(float(demand_signal), 3),
                int(stock_units),
                round(float(competitor_price), 2),
                1 if is_essential else 0,
                1 if bounded_flag else 0,
                bounded_reason,
                explanation,
                now,
            ),
        )


def get_pricing_history(limit: int = 50, db_path: Path | str | None = None) -> pd.DataFrame:
    with get_connection(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT l.log_id, l.product_id, p.name AS product_name, l.base_price,
                   l.suggested_price, l.price_diff_pct, l.demand_signal,
                   l.stock_units, l.competitor_price, l.is_essential,
                   l.bounded_flag, l.bounded_reason, l.created_at
            FROM pricing_logs l
            LEFT JOIN products p ON l.product_id = p.product_id
            ORDER BY l.log_id DESC
            LIMIT ?
            """,
            conn,
            params=(int(limit),),
        )


def log_chat_interaction(
    session_id: str,
    user_message: str,
    detected_intent: str,
    bot_reply: str,
    db_path: Path | str | None = None,
) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO chat_logs (session_id, user_message, detected_intent, bot_reply, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, user_message, detected_intent, bot_reply, now),
        )


def create_support_ticket(
    customer_name: str,
    customer_email: str,
    issue_category: str,
    priority: str,
    subject: str,
    description: str,
    order_id: str = "",
    db_path: Path | str | None = None,
) -> dict[str, Any]:
    """Create and persist a customer support ticket with a unique TKT-XXXX identifier."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM support_tickets").fetchone()[0]
        ticket_id = f"TKT-{1001 + count}"
        conn.execute(
            """
            INSERT INTO support_tickets (
                ticket_id, customer_name, customer_email, order_id,
                issue_category, priority, subject, description, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Open', ?)
            """,
            (
                ticket_id,
                customer_name.strip(),
                customer_email.strip(),
                order_id.strip().upper(),
                issue_category.strip(),
                priority.strip(),
                subject.strip(),
                description.strip(),
                now,
            ),
        )
    return {
        "ticket_id": ticket_id,
        "customer_name": customer_name.strip(),
        "customer_email": customer_email.strip(),
        "order_id": order_id.strip().upper(),
        "issue_category": issue_category.strip(),
        "priority": priority.strip(),
        "subject": subject.strip(),
        "status": "Open",
        "created_at": now,
    }


def get_support_tickets(limit: int = 50, db_path: Path | str | None = None) -> pd.DataFrame:
    with get_connection(db_path) as conn:
        return pd.read_sql_query(
            "SELECT * FROM support_tickets ORDER BY created_at DESC LIMIT ?",
            conn,
            params=(int(limit),),
        )

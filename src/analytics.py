"""Retail & E-Commerce Analytics Engine.

Computes executive KPIs, revenue time series, category performance, top-selling
products, inventory health classifications, customer segmentation, and
AI-generated operational insights directly from SQLite tables.
"""

from __future__ import annotations

from typing import Any

import pandas as pd


def compute_executive_kpis(
    products_df: pd.DataFrame,
    customers_df: pd.DataFrame,
    orders_df: pd.DataFrame,
    transactions_df: pd.DataFrame,
) -> dict[str, Any]:
    """Compute core platform KPIs from live database DataFrames."""
    total_revenue = float(transactions_df["total_amount"].sum()) if not transactions_df.empty else 0.0
    total_tx = int(len(transactions_df))
    aov = total_revenue / total_tx if total_tx > 0 else 0.0
    delivered = int((orders_df["status"] == "Delivered").sum()) if not orders_df.empty else 0
    non_cancelled = int((orders_df["status"] != "Cancelled").sum()) if not orders_df.empty else 0
    fulfillment_rate = (delivered / non_cancelled * 100.0) if non_cancelled > 0 else 0.0
    low_stock_count = int((products_df["stock"] <= 15).sum()) if not products_df.empty else 0
    essential_count = int((products_df["is_essential"] == 1).sum()) if not products_df.empty else 0

    return {
        "total_products": int(len(products_df)),
        "total_categories": int(products_df["category"].nunique()) if not products_df.empty else 0,
        "total_customers": int(len(customers_df)),
        "total_orders": int(len(orders_df)),
        "total_transactions": total_tx,
        "total_revenue": round(total_revenue, 2),
        "avg_order_value": round(aov, 2),
        "fulfillment_rate_pct": round(fulfillment_rate, 1),
        "low_stock_count": low_stock_count,
        "essential_count": essential_count,
    }


def build_monthly_revenue_trend(transactions_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate transactions into chronological monthly revenue & order counts."""
    if transactions_df.empty:
        return pd.DataFrame(columns=["month", "revenue", "orders", "units"])
    df = transactions_df.copy()
    df["month"] = pd.to_datetime(df["transaction_date"]).dt.to_period("M").astype(str)
    grouped = (
        df.groupby("month", as_index=False)
        .agg(
            revenue=("total_amount", "sum"),
            orders=("transaction_id", "count"),
            units=("quantity", "sum"),
        )
        .sort_values("month")
    )
    grouped["revenue"] = grouped["revenue"].round(2)
    return grouped


def build_category_performance(transactions_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue, units sold, order share, and avg rating per category."""
    if transactions_df.empty:
        return pd.DataFrame()
    cat_tx = (
        transactions_df.groupby("category", as_index=False)
        .agg(
            revenue=("total_amount", "sum"),
            orders=("transaction_id", "count"),
            units_sold=("quantity", "sum"),
            avg_ticket=("total_amount", "mean"),
        )
    )
    cat_prod = (
        products_df.groupby("category", as_index=False)
        .agg(sku_count=("product_id", "count"), avg_rating=("rating", "mean"), total_stock=("stock", "sum"))
    )
    merged = cat_tx.merge(cat_prod, on="category", how="left").sort_values("revenue", ascending=False)
    merged["revenue"] = merged["revenue"].round(2)
    merged["avg_ticket"] = merged["avg_ticket"].round(2)
    merged["avg_rating"] = merged["avg_rating"].round(2)
    total_rev = merged["revenue"].sum()
    merged["revenue_share_pct"] = ((merged["revenue"] / total_rev) * 100.0).round(1) if total_rev > 0 else 0.0
    return merged


def build_top_products(transactions_df: pd.DataFrame, products_df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Rank top-selling products by revenue and units sold."""
    if transactions_df.empty or products_df.empty:
        return pd.DataFrame()
    agg = (
        transactions_df.groupby("product_id", as_index=False)
        .agg(revenue=("total_amount", "sum"), units_sold=("quantity", "sum"), orders=("transaction_id", "count"))
    )
    merged = agg.merge(
        products_df[["product_id", "name", "category", "brand", "current_price", "rating", "stock"]],
        on="product_id",
        how="left",
    ).sort_values("revenue", ascending=False)
    merged["revenue"] = merged["revenue"].round(2)
    return merged.head(top_n)


def build_inventory_health(products_df: pd.DataFrame) -> pd.DataFrame:
    """Classify inventory status and compute stock value & reorder flags."""
    if products_df.empty:
        return pd.DataFrame()
    df = products_df.copy()

    def _status(stock: int) -> str:
        if stock <= 10:
            return "Critical (Low Stock)"
        if stock <= 25:
            return "Watchlist"
        if stock >= 60:
            return "Overstocked"
        return "Healthy"

    df["stock_status"] = df["stock"].apply(_status)
    df["inventory_value"] = (df["stock"] * df["cost_price"]).round(2)
    df["retail_value"] = (df["stock"] * df["current_price"]).round(2)
    return df.sort_values("stock", ascending=True)


def build_customer_segmentation(customers_df: pd.DataFrame) -> pd.DataFrame:
    """Segment customers into actionable value tiers based on orders and lifetime spend."""
    if customers_df.empty:
        return pd.DataFrame()
    df = customers_df.copy()

    def _segment(row: pd.Series) -> str:
        spend = float(row["lifetime_spend"])
        orders = int(row["total_orders"])
        if spend >= 25000 or orders >= 5:
            return "VIP Champions"
        if spend >= 12000 or orders >= 3:
            return "Loyal Regulars"
        if orders >= 1:
            return "Active Shoppers"
        return "Dormant / New"

    df["segment"] = df.apply(_segment, axis=1)
    return df


def generate_ai_executive_insights(
    products_df: pd.DataFrame,
    customers_df: pd.DataFrame,
    orders_df: pd.DataFrame,
    transactions_df: pd.DataFrame,
    exp_metrics: dict[str, Any] | None = None,
) -> list[dict[str, str]]:
    """Derive live, data-backed operational insights across catalog, orders, pricing, and ML."""
    insights: list[dict[str, str]] = []

    if not transactions_df.empty:
        cat_rev = transactions_df.groupby("category")["total_amount"].sum()
        top_cat = str(cat_rev.idxmax())
        top_cat_rev = float(cat_rev.max())
        share = (top_cat_rev / float(cat_rev.sum())) * 100.0
        insights.append(
            {
                "badge": "Revenue Leader",
                "title": f"{top_cat} drives {share:.1f}% of platform revenue",
                "detail": f"Generated ₹{top_cat_rev:,.0f} across recorded transactions; prime candidate for cross-sell bundling.",
            }
        )

    if not products_df.empty:
        low_stock = products_df[products_df["stock"] <= 12].sort_values("stock")
        if not low_stock.empty:
            top_item = low_stock.iloc[0]
            insights.append(
                {
                    "badge": "Inventory Alert",
                    "title": f"{len(low_stock)} SKUs are below reorder threshold (≤12 units)",
                    "detail": f"Lowest stock: {top_item['name']} ({int(top_item['stock'])} left). Scarcity pricing safeguard limits surge to +25%.",
                }
            )

    if not customers_df.empty:
        high_tiers = customers_df[customers_df["loyalty_tier"].isin(["Gold", "Platinum"])]
        tier_share = (
            high_tiers["lifetime_spend"].sum() / max(customers_df["lifetime_spend"].sum(), 1.0)
        ) * 100.0
        insights.append(
            {
                "badge": "Customer Retention",
                "title": f"Gold & Platinum members contribute {tier_share:.1f}% of spend",
                "detail": f"{len(high_tiers)} high-tier members out of {len(customers_df)} profiles qualify for express shipping & personalized bundles.",
            }
        )

    if exp_metrics and exp_metrics.get("metrics"):
        best = max(exp_metrics["metrics"], key=lambda m: m["f1_score"])
        insights.append(
            {
                "badge": "ML Intelligence",
                "title": f"{best['model']} leads purchase prediction ({best['f1_score']:.1f}% F1)",
                "detail": f"Measured on {exp_metrics.get('test_samples', 0)} stratified test sessions (Accuracy: {best['accuracy']:.1f}%, ROC-AUC: {best['roc_auc']:.1f}%).",
            }
        )

    return insights

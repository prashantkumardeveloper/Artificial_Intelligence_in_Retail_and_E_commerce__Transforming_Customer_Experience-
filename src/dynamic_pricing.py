"""Adaptive Dynamic Pricing Engine with Ethical Fairness Safeguards.

Computes transparent, rule-bound price recommendations from demand elasticity,
inventory scarcity, competitor benchmarks, sales velocity, and quality ratings,
while enforcing surge caps, markdown floors, essential-goods protection, and
strictly prohibiting demographic/personal attribute discrimination.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.database import log_pricing_event


class DynamicPricingEngine:
    """Multi-signal dynamic pricing simulator with explicit ethical guardrails."""

    def __init__(
        self,
        max_surge_pct: float = 0.25,
        max_discount_pct: float = 0.20,
        min_margin_over_cost: float = 1.05,
        db_path: Path | str | None = None,
    ) -> None:
        self.max_surge_pct = float(max_surge_pct)
        self.max_discount_pct = float(max_discount_pct)
        self.min_margin_over_cost = float(min_margin_over_cost)
        self.db_path = db_path

    def calculate_price(
        self,
        base_price: float,
        demand_signal: float = 0.50,
        stock_units: int = 25,
        competitor_price: float | None = None,
        product_rating: float = 4.5,
        units_sold_30d: int = 60,
        cost_price: float | None = None,
        is_essential: bool = False,
        product_id: str | None = None,
        save_to_log: bool = False,
    ) -> dict[str, Any]:
        """Compute bounded dynamic price with component-level transparency.

        Note: Customer demographics or personal identifiers are intentionally
        excluded from inputs to enforce non-discriminatory pricing fairness.
        """
        base = max(float(base_price), 1.0)
        demand = float(np.clip(demand_signal, 0.0, 1.0))
        stock = max(int(stock_units), 0)
        comp = float(competitor_price) if competitor_price and competitor_price > 0 else base
        rating = float(np.clip(product_rating, 1.0, 5.0))
        velocity = max(int(units_sold_30d), 0)

        # 1. Demand Elasticity Component (-12% at demand=0 to +12% at demand=1)
        demand_adj = (demand - 0.50) * 0.24

        # 2. Inventory Scarcity / Overstock Component
        if stock <= 5:
            scarcity_adj = 0.08
        elif stock <= 12:
            scarcity_adj = 0.04
        elif stock >= 60:
            scarcity_adj = -0.06
        elif stock >= 45:
            scarcity_adj = -0.03
        else:
            scarcity_adj = 0.0

        # 3. Competitor Benchmark Alignment (pull 25% toward market gap, capped +/-8%)
        comp_gap = (comp - base) / base
        comp_adj = float(np.clip(comp_gap * 0.25, -0.08, 0.08))

        # 4. Popularity & Quality Momentum (rating + 30d sales velocity)
        rating_adj = (rating - 4.2) * 0.025
        velocity_adj = 0.02 if velocity >= 100 else (-0.015 if velocity < 25 else 0.0)
        quality_adj = float(np.clip(rating_adj + velocity_adj, -0.04, 0.05))

        raw_adj = demand_adj + scarcity_adj + comp_adj + quality_adj
        raw_price = base * (1.0 + raw_adj)

        # Ethical Fairness Safeguards
        bounded_flag = False
        reasons: list[str] = []
        final_adj = raw_adj

        if is_essential and final_adj > 0.0:
            final_adj = 0.0
            bounded_flag = True
            reasons.append("Essential Goods Protection: Surge pricing blocked (0% max increase).")

        if final_adj > self.max_surge_pct:
            final_adj = self.max_surge_pct
            bounded_flag = True
            reasons.append(f"Surge Ceiling Cap: Clamped increase to +{self.max_surge_pct * 100:.0f}%.")

        if final_adj < -self.max_discount_pct:
            final_adj = -self.max_discount_pct
            bounded_flag = True
            reasons.append(f"Floor Bound Cap: Clamped markdown to -{self.max_discount_pct * 100:.0f}%.")

        suggested_price = round(base * (1.0 + final_adj), 2)

        # Cost-floor protection if cost_price is known
        if cost_price is not None and cost_price > 0:
            min_viable = round(float(cost_price) * self.min_margin_over_cost, 2)
            if suggested_price < min_viable and min_viable <= base:
                suggested_price = min_viable
                bounded_flag = True
                reasons.append(f"Supplier Cost Floor: Protected minimum sustainable price (₹{min_viable:,.2f}).")

        price_diff = round(suggested_price - base, 2)
        price_diff_pct = round((price_diff / base) * 100.0, 2)

        explanation = (
            f"Base ₹{base:,.2f} → Suggested ₹{suggested_price:,.2f} ({price_diff_pct:+.1f}%). "
            f"Signals: Demand {demand_adj * 100:+.1f}%, Inventory {scarcity_adj * 100:+.1f}%, "
            f"Competitor {comp_adj * 100:+.1f}%, Quality/Velocity {quality_adj * 100:+.1f}%."
        )
        if bounded_flag:
            explanation += " Safeguard active: " + " ".join(reasons)

        result = {
            "base_price": round(base, 2),
            "raw_unbounded_price": round(raw_price, 2),
            "suggested_price": suggested_price,
            "price_diff": price_diff,
            "price_diff_pct": price_diff_pct,
            "demand_impact_inr": round(base * demand_adj, 2),
            "scarcity_impact_inr": round(base * scarcity_adj, 2),
            "comp_impact_inr": round(base * comp_adj, 2),
            "rating_impact_inr": round(base * quality_adj, 2),
            "bounded_flag": bounded_flag,
            "bounded_reason": " ".join(reasons),
            "explanation": explanation,
            "ethical_checks": {
                "essential_protection": bool(is_essential),
                "surge_cap_enforced": True,
                "floor_bound_enforced": True,
                "demographic_features_used": False,
            },
        }

        if save_to_log and product_id:
            log_pricing_event(
                product_id=product_id,
                base_price=base,
                suggested_price=suggested_price,
                price_diff_pct=price_diff_pct,
                demand_signal=demand,
                stock_units=stock,
                competitor_price=comp,
                is_essential=is_essential,
                bounded_flag=bounded_flag,
                bounded_reason=result["bounded_reason"],
                explanation=explanation,
                db_path=self.db_path,
            )

        return result

    def simulate_price_curve(
        self,
        base_price: float,
        stock_units: int = 25,
        competitor_price: float | None = None,
        product_rating: float = 4.5,
        is_essential: bool = False,
    ) -> pd.DataFrame:
        """Simulate suggested price across the full 0.0 to 1.0 demand spectrum."""
        rows = []
        for d in np.linspace(0.0, 1.0, 21):
            res = self.calculate_price(
                base_price=base_price,
                demand_signal=float(d),
                stock_units=stock_units,
                competitor_price=competitor_price,
                product_rating=product_rating,
                is_essential=is_essential,
                save_to_log=False,
            )
            rows.append(
                {
                    "Demand Index": round(float(d), 2),
                    "Suggested Price (₹)": res["suggested_price"],
                    "Adjustment (%)": res["price_diff_pct"],
                }
            )
        return pd.DataFrame(rows)


def get_pricing_engine(db_path: Path | str | None = None) -> DynamicPricingEngine:
    """Factory helper returning a DynamicPricingEngine instance."""
    return DynamicPricingEngine(db_path=db_path)

"""Comprehensive unit and integration tests for RetailMind AI."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.analytics import (
    build_category_performance,
    build_customer_segmentation,
    build_inventory_health,
    build_monthly_revenue_trend,
    build_top_products,
    compute_executive_kpis,
    generate_ai_executive_insights,
)
from src.chatbot import get_chatbot
from src.config import APP_CONFIG, DEVELOPER_INFO
from src.database import (
    create_support_ticket,
    get_order_by_id,
    get_pricing_history,
    get_support_tickets,
    load_customers_df,
    load_orders_df,
    load_products_df,
    load_transactions_df,
    search_products,
)
from src.dynamic_pricing import get_pricing_engine
from src.evaluation import (
    PAPER_REPORTED_RESULTS,
    build_paper_vs_experimental_comparison,
    load_confusion_matrices,
    load_experimental_metrics,
)
from src.generate_demo_data import seed_database
from src.recommender import get_recommender
from src.train_models import predict_purchase_intent, train_and_evaluate


class TestRetailMindPlatform(unittest.TestCase):
    """End-to-end verification across configuration, DB, AI engines, ML, and analytics."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = tempfile.TemporaryDirectory()
        tmp_path = Path(cls._tmpdir.name)
        cls.db_path = tmp_path / "test_retail.db"
        cls.models_dir = tmp_path / "models"
        cls.reports_dir = tmp_path / "reports"
        cls.seed_counts = seed_database(db_path=cls.db_path, seed=42)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmpdir.cleanup()

    def test_01_developer_branding_and_config(self) -> None:
        self.assertEqual(DEVELOPER_INFO.name, "Prashant Kumar")
        self.assertEqual(DEVELOPER_INFO.email, "developer.prashant.kumar@gmail.com")
        self.assertEqual(DEVELOPER_INFO.phone, "+91 8102985206")
        self.assertEqual(DEVELOPER_INFO.email_href, "mailto:developer.prashant.kumar@gmail.com")
        self.assertEqual(DEVELOPER_INFO.phone_href, "tel:+918102985206")
        self.assertGreater(len(APP_CONFIG.app_name), 0)

    def test_02_database_seed_and_queries(self) -> None:
        self.assertEqual(self.seed_counts["products"], 40)
        self.assertEqual(self.seed_counts["customers"], 250)
        self.assertEqual(self.seed_counts["orders"], 150)
        self.assertEqual(self.seed_counts["transactions"], 800)

        order = get_order_by_id("ORD-1002", db_path=self.db_path)
        self.assertIsNotNone(order)
        self.assertEqual(order["order_id"], "ORD-1002")

        missing = get_order_by_id("ORD-999999", db_path=self.db_path)
        self.assertIsNone(missing)

        hits = search_products("wireless headphones", limit=3, db_path=self.db_path)
        self.assertGreater(len(hits), 0)

        ticket = create_support_ticket(
            customer_name="Test User",
            customer_email="test@example.com",
            issue_category="Order Tracking",
            priority="High",
            subject="Need tracking update",
            description="Checking shipment status.",
            order_id="ORD-1002",
            db_path=self.db_path,
        )
        self.assertTrue(ticket["ticket_id"].startswith("TKT-"))
        tickets_df = get_support_tickets(limit=10, db_path=self.db_path)
        self.assertIn(ticket["ticket_id"], tickets_df["ticket_id"].values)

    def test_03_hybrid_recommender_and_xai(self) -> None:
        rec = get_recommender(db_path=self.db_path)
        results = rec.recommend(
            customer_id="CUST-1001",
            category="Electronics",
            max_budget=9000.0,
            min_rating=4.0,
            in_stock_only=True,
            top_k=5,
        )
        self.assertGreater(len(results), 0)
        for item in results:
            self.assertEqual(item["category"], "Electronics")
            self.assertLessEqual(item["price"], 9000.0)
            self.assertGreaterEqual(item["rating"], 4.0)
            self.assertGreater(item["stock"], 0)
            self.assertGreater(len(item["explanations"]), 0)

        # Product-to-product similarity
        similar = rec.find_similar_products("PRD-101", top_k=3)
        self.assertEqual(len(similar), 3)
        self.assertTrue(all(s["product_id"] != "PRD-101" for s in similar))

        # Empty result graceful handling
        empty = rec.recommend(max_budget=1.0, db_path=None) if False else rec.recommend(max_budget=1.0)
        self.assertEqual(empty, [])

    def test_04_support_chatbot_intents(self) -> None:
        bot = get_chatbot(db_path=self.db_path)

        r_order = bot.respond("Where is my order ORD-1002?")
        self.assertEqual(r_order["intent"], "order_tracking")
        self.assertIn("ORD-1002", r_order["reply"])

        r_prod = bot.respond("Do you have wireless headphones?")
        self.assertIn("AeroSound", r_prod["reply"])

        r_ret = bot.respond("What is your return and refund policy?")
        self.assertEqual(r_ret["intent"], "return_refund")
        self.assertIn("30 days", r_ret["reply"])

        r_pay = bot.respond("Do you support UPI and EMI?")
        self.assertEqual(r_pay["intent"], "payment_emi")

        r_empty = bot.respond("   ")
        self.assertEqual(r_empty["intent"], "empty")

    def test_05_dynamic_pricing_and_ethical_safeguards(self) -> None:
        engine = get_pricing_engine(db_path=self.db_path)

        # High demand + low stock should increase price, clamped at +25%
        surge = engine.calculate_price(
            base_price=5000.0,
            demand_signal=1.0,
            stock_units=2,
            competitor_price=7000.0,
            product_rating=5.0,
            is_essential=False,
            product_id="PRD-101",
            save_to_log=True,
        )
        self.assertGreater(surge["suggested_price"], 5000.0)
        self.assertLessEqual(surge["price_diff_pct"], 25.0)
        self.assertFalse(surge["ethical_checks"]["demographic_features_used"])

        # Essential goods protection must prevent surge > 0
        essential = engine.calculate_price(
            base_price=1000.0,
            demand_signal=1.0,
            stock_units=2,
            competitor_price=1500.0,
            product_rating=4.9,
            is_essential=True,
        )
        self.assertLessEqual(essential["suggested_price"], 1000.0)
        self.assertTrue(essential["bounded_flag"])

        # Audit log recorded
        logs = get_pricing_history(limit=5, db_path=self.db_path)
        self.assertGreater(len(logs), 0)

        curve = engine.simulate_price_curve(base_price=2000.0, stock_units=20)
        self.assertEqual(len(curve), 21)

    def test_06_ml_pipeline_and_research_comparison(self) -> None:
        payload = train_and_evaluate(
            random_seed=42,
            models_dir=self.models_dir,
            reports_dir=self.reports_dir,
        )
        self.assertEqual(len(payload["metrics"]), 4)
        self.assertEqual(payload["test_samples"], 640)

        loaded_metrics = load_experimental_metrics(reports_dir=self.reports_dir)
        self.assertIsNotNone(loaded_metrics)

        cms = load_confusion_matrices(reports_dir=self.reports_dir)
        self.assertEqual(len(cms), 4)
        for cm in cms.values():
            self.assertEqual(cm["tn"] + cm["fp"] + cm["fn"] + cm["tp"], 640)

        comp = build_paper_vs_experimental_comparison(reports_dir=self.reports_dir)
        self.assertEqual(len(comp), len(PAPER_REPORTED_RESULTS))
        # Verify experimental numbers are genuinely measured, not hardcoded to paper values
        self.assertNotEqual(float(comp.iloc[0]["Our Accuracy (%)"]), float(comp.iloc[0]["Paper Accuracy (%)"]))

        pred = predict_purchase_intent(
            {
                "pages_viewed": 14,
                "time_on_site_min": 18.0,
                "cart_additions": 3,
                "previous_purchases": 5,
                "avg_order_value": 4200.0,
                "discount_offered_pct": 15,
                "loyalty_score": 3,
                "email_click_rate": 0.65,
                "chatbot_engaged": 1,
                "price_sensitivity": 0.6,
                "days_since_last_visit": 3,
            },
            models_dir=self.models_dir,
        )
        self.assertEqual(len(pred["model_breakdown"]), 4)
        self.assertGreaterEqual(pred["ensemble_probability_pct"], 0.0)
        self.assertLessEqual(pred["ensemble_probability_pct"], 100.0)

    def test_07_retail_analytics_aggregations(self) -> None:
        p_df = load_products_df(self.db_path)
        c_df = load_customers_df(self.db_path)
        o_df = load_orders_df(self.db_path)
        t_df = load_transactions_df(self.db_path)

        kpis = compute_executive_kpis(p_df, c_df, o_df, t_df)
        self.assertGreater(kpis["total_revenue"], 0.0)
        self.assertEqual(kpis["total_products"], 40)

        monthly = build_monthly_revenue_trend(t_df)
        self.assertGreater(len(monthly), 0)

        cat_perf = build_category_performance(t_df, p_df)
        self.assertEqual(len(cat_perf), 6)

        top_p = build_top_products(t_df, p_df, top_n=5)
        self.assertEqual(len(top_p), 5)

        inv = build_inventory_health(p_df)
        self.assertIn("stock_status", inv.columns)

        seg = build_customer_segmentation(c_df)
        self.assertIn("segment", seg.columns)

        insights = generate_ai_executive_insights(p_df, c_df, o_df, t_df)
        self.assertGreaterEqual(len(insights), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)

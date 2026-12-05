"""RetailMind AI — Artificial Intelligence in Retail and E-commerce: Transforming Customer Experience.

Main Streamlit SaaS application entry point.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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
    get_pricing_history,
    get_support_tickets,
    init_db,
    load_customers_df,
    load_orders_df,
    load_products_df,
    load_transactions_df,
)
from src.dynamic_pricing import get_pricing_engine
from src.evaluation import (
    PAPER_REPORTED_RESULTS,
    build_paper_vs_experimental_comparison,
    load_confusion_matrices,
    load_experimental_metrics,
    load_feature_importances,
    plot_confusion_matrix_heatmap,
    plot_feature_importance_chart,
    plot_metrics_comparison_chart,
    plot_radar_comparison,
    plot_roc_curves,
)
from src.recommender import get_recommender
from src.train_models import predict_purchase_intent, train_and_evaluate
from src.ui_components import (
    inject_global_styles,
    render_developer_support_section,
    render_footer,
    render_kpi_grid,
    render_page_header,
)

# Page Configuration
st.set_page_config(
    page_title=f"{APP_CONFIG.app_name} | AI Retail & E-Commerce Platform",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_styles()

# Bootstrap database & ML models once per server lifecycle
@st.cache_resource
def bootstrap_platform() -> bool:
    """Initialize SQLite schema/demo data once and ensure trained ML artifacts exist."""
    init_db()
    if APP_CONFIG.auto_train_models and load_experimental_metrics() is None:
        train_and_evaluate(random_seed=APP_CONFIG.ml_random_seed)
    return True


bootstrap_platform()


@st.cache_data(ttl=60)
def fetch_products() -> pd.DataFrame:
    return load_products_df()


@st.cache_data(ttl=60)
def fetch_customers() -> pd.DataFrame:
    return load_customers_df()


@st.cache_data(ttl=60)
def fetch_orders() -> pd.DataFrame:
    return load_orders_df()


@st.cache_data(ttl=60)
def fetch_transactions() -> pd.DataFrame:
    return load_transactions_df()


products_df = fetch_products()
customers_df = fetch_customers()
orders_df = fetch_orders()
transactions_df = fetch_transactions()

PAGES = [
    "🏠 Home Dashboard",
    "🎯 AI Product Recommender",
    "💬 AI Customer Support",
    "📈 Dynamic Pricing Engine",
    "🤖 Purchase Intent Prediction",
    "📊 Retail Analytics",
    "📑 Research & Model Audit",
    "🗄️ Data & Inventory Explorer",
]

if "active_page" not in st.session_state:
    st.session_state.active_page = PAGES[0]


def navigate_to(page_name: str) -> None:
    st.session_state.active_page = page_name


# -------------------------------------------------------------------------------------------------
# SIDEBAR NAVIGATION & PLATFORM STATUS
# -------------------------------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f"""
        <div style="padding:0.4rem 0 0.6rem 0;">
            <div style="font-size:1.35rem; font-weight:800; color:#0F172A;">🛍️ {APP_CONFIG.app_name}</div>
            <div style="font-size:0.8rem; color:#64748B;">v{APP_CONFIG.version} • Retail AI Intelligence</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")

    selected_page = st.radio(
        "Workspace Navigation",
        PAGES,
        index=PAGES.index(st.session_state.active_page),
        label_visibility="collapsed",
    )
    if selected_page != st.session_state.active_page:
        st.session_state.active_page = selected_page

    st.markdown("---")
    st.markdown("##### System Health")
    st.success("SQLite DBMS Connected")
    st.success("AI & ML Engines Ready")
    st.info("Mode: Synthetic Demo Data")

    st.markdown("---")
    st.markdown(
        f"""
        <div style="font-size:0.8rem; color:#475569; line-height:1.6;">
            <b>Developer:</b> {DEVELOPER_INFO.name}<br>
            <a href="{DEVELOPER_INFO.email_href}" style="color:#2563EB; text-decoration:none;">{DEVELOPER_INFO.email}</a><br>
            <a href="{DEVELOPER_INFO.phone_href}" style="color:#2563EB; text-decoration:none;">{DEVELOPER_INFO.phone}</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

active_page = st.session_state.active_page


# -------------------------------------------------------------------------------------------------
# PAGE 1: HOME DASHBOARD
# -------------------------------------------------------------------------------------------------
if active_page == "🏠 Home Dashboard":
    render_page_header(
        title="Artificial Intelligence in Retail & E-Commerce",
        subtitle=(
            "Unified AI Intelligence Platform transforming customer experience through personalized "
            "recommendations, conversational support, ethical dynamic pricing, and purchase prediction."
        ),
        badge="Executive Control Center",
    )

    exp_metrics = load_experimental_metrics()
    kpis = compute_executive_kpis(products_df, customers_df, orders_df, transactions_df)

    # Top KPI Strip (responsive CSS grid avoids mid-word wrapping on tablet/1280px)
    render_kpi_grid(
        [
            ("Catalog SKUs", f"{kpis['total_products']}", f"Across {kpis['total_categories']} categories"),
            ("Customer Profiles", f"{kpis['total_customers']}", "4 loyalty tiers active"),
            ("Trackable Orders", f"{kpis['total_orders']}", f"{kpis['fulfillment_rate_pct']}% fulfilled"),
            ("Gross Revenue", f"₹{kpis['total_revenue']:,.0f}", f"AOV ₹{kpis['avg_order_value']:,.0f}"),
            ("Low-Stock Alerts", f"{kpis['low_stock_count']}", f"{kpis['essential_count']} essential protected"),
        ]
    )

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    # Quick Module Navigation (2 rows of 3 with concise labels so tablet/desktop stay crisp)
    st.markdown("### 🚀 Quick Module Navigation")
    quick_targets = [
        ("🎯 Recommender", "🎯 AI Product Recommender"),
        ("💬 Support Bot", "💬 AI Customer Support"),
        ("📈 Dynamic Pricing", "📈 Dynamic Pricing Engine"),
        ("🤖 Purchase ML", "🤖 Purchase Intent Prediction"),
        ("📊 Retail Analytics", "📊 Retail Analytics"),
        ("📑 Research Audit", "📑 Research & Model Audit"),
    ]
    row1 = st.columns(3)
    for col, (label, target) in zip(row1, quick_targets[:3]):
        with col:
            st.button(label, width="stretch", on_click=navigate_to, args=(target,))
    row2 = st.columns(3)
    for col, (label, target) in zip(row2, quick_targets[3:]):
        with col:
            st.button(label, width="stretch", on_click=navigate_to, args=(target,))

    st.markdown("---")

    # Revenue Visualization + AI-Powered Insights
    chart_col, insight_col = st.columns([1.35, 0.95])
    with chart_col:
        st.markdown("### 📈 Monthly Revenue & Order Velocity")
        monthly_df = build_monthly_revenue_trend(transactions_df)
        fig_rev = px.area(
            monthly_df,
            x="month",
            y="revenue",
            markers=True,
            labels={"month": "Month", "revenue": "Revenue (₹)"},
            color_discrete_sequence=["#2563EB"],
        )
        fig_rev.update_layout(template="plotly_white", height=320, margin=dict(l=15, r=15, t=20, b=15))
        st.plotly_chart(fig_rev, width="stretch")

    with insight_col:
        st.markdown("### 🧠 AI-Powered Operational Insights")
        insights = generate_ai_executive_insights(
            products_df, customers_df, orders_df, transactions_df, exp_metrics
        )
        for item in insights:
            st.markdown(
                f"""
                <div class="insight-card">
                    <span class="pill-blue">{item['badge']}</span>
                    <div style="font-weight:700; color:#0F172A; margin-top:0.35rem;">{item['title']}</div>
                    <div style="font-size:0.86rem; color:#475569; margin-top:0.15rem;">{item['detail']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Category Share + Recent Transactions
    c_left, c_right = st.columns([0.9, 1.3])
    with c_left:
        st.markdown("### 🗂️ Category Revenue Share")
        cat_perf = build_category_performance(transactions_df, products_df)
        fig_cat = px.pie(
            cat_perf,
            names="category",
            values="revenue",
            hole=0.48,
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_cat.update_layout(template="plotly_white", height=320, margin=dict(l=10, r=10, t=15, b=10))
        st.plotly_chart(fig_cat, width="stretch")

    with c_right:
        st.markdown("### 🧾 Recent Customer Transactions")
        recent_orders = (
            orders_df.sort_values("order_date", ascending=False)
            .head(8)[["order_id", "customer_name", "product_name", "total_amount", "status", "order_date"]]
        )
        st.dataframe(
            recent_orders.style.format({"total_amount": "₹{:,.2f}"}),
            width="stretch",
            hide_index=True,
            height=305,
        )

    st.markdown("---")

    # Architecture & Research Context
    with st.expander("🏛️ Four-Layer System Architecture & Research Attribution", expanded=False):
        arch_c1, arch_c2 = st.columns([1.15, 0.85])
        with arch_c1:
            st.markdown(
                f"""
                **Academic Reference**: {DEVELOPER_INFO.paper_citation}, *"{DEVELOPER_INFO.paper_title}"* ({DEVELOPER_INFO.affiliation}).
                1. **Layer 1 — Acquisition**: Browsing, search queries, cart actions, and order events.
                2. **Layer 2 — Storage (SQLite DBMS)**: Relational tables for products, customers, orders, transactions, interactions, pricing audit logs, chat logs, and support tickets.
                3. **Layer 3 — AI/ML Intelligence**: Hybrid Recommender (TF-IDF + Collaborative Filtering), Local NLU Support Engine, Fair Dynamic Pricing, and LR/RF/XGBoost/Hybrid Voting Classifier.
                4. **Layer 4 — Presentation**: Multi-module SaaS Analytics & Simulation Dashboard.
                """
            )
        with arch_c2:
            st.info(
                "🔬 **Research Integrity Notice**: All catalog, customer, order, and ML training records are "
                "transparently generated synthetic demonstration data. Published paper benchmarks (Table I) "
                "are separated from independently measured experimental results."
            )

    st.markdown("---")
    render_developer_support_section()


# -------------------------------------------------------------------------------------------------
# PAGE 2: AI PRODUCT RECOMMENDER
# -------------------------------------------------------------------------------------------------
elif active_page == "🎯 AI Product Recommender":
    render_page_header(
        title="AI Product Recommendation Engine",
        subtitle="Hybrid Content-Based (TF-IDF) + Collaborative Filtering with Explainable AI (XAI) Justifications",
        badge="Personalization & XAI",
    )

    recommender = get_recommender()
    mode_tab1, mode_tab2 = st.tabs(["🎯 Personalized Shopper Recommendations", "🔗 Product-to-Product Similarity"])

    with mode_tab1:
        with st.expander("🎛️ Shopper Profile, Filters & Fusion Controls", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                cust_opts = ["None (Guest Shopper)"] + [
                    f"{r['customer_id']} — {r['name']} ({r['loyalty_tier']}, {r['preferred_category']})"
                    for _, r in customers_df.head(30).iterrows()
                ]
                sel_cust_str = st.selectbox("Customer Profile", cust_opts)
                if sel_cust_str != "None (Guest Shopper)":
                    sel_cid = sel_cust_str.split(" — ")[0]
                    cust_profile = recommender.get_customer_profile(sel_cid)
                else:
                    sel_cid = None
                    cust_profile = None

            with c2:
                cats = ["All Categories"] + sorted(products_df["category"].unique().tolist())
                def_idx = (
                    cats.index(cust_profile["preferred_category"])
                    if cust_profile and cust_profile.get("preferred_category") in cats
                    else 0
                )
                sel_cat = st.selectbox("Category Filter", cats, index=def_idx)

            with c3:
                def_budget = float(cust_profile.get("budget", 8000.0)) if cust_profile else 8000.0
                max_budget = st.number_input(
                    "Maximum Budget (₹)", min_value=500.0, max_value=100000.0, value=def_budget, step=500.0
                )

            f1, f2 = st.columns([1.3, 1.0])
            with f1:
                search_q = st.text_input(
                    "Keyword / Semantic Search",
                    placeholder="e.g. wireless, ergonomic, stainless steel, waterproof",
                )
            with f2:
                pref_tags = st.multiselect(
                    "Preference Tags (Optional)",
                    ["wireless", "fitness", "ergonomic", "essential", "travel", "skincare", "kitchen"],
                )
            f3, f4 = st.columns([1.3, 1.0])
            with f3:
                min_rating = st.slider("Min Rating", 0.0, 5.0, 4.0, 0.1)
            with f4:
                st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
                in_stock_only = st.checkbox("In-Stock Only", value=True)

            with st.expander("⚙️ Adjust Hybrid Scoring Weights"):
                wc1, wc2, wc3 = st.columns(3)
                with wc1:
                    w_content = st.slider("Content Similarity Weight", 0.0, 1.0, 0.45, 0.05)
                with wc2:
                    w_collab = st.slider("Collaborative Affinity Weight", 0.0, 1.0, 0.35, 0.05)
                with wc3:
                    w_rating = st.slider("Rating & Popularity Weight", 0.0, 1.0, 0.20, 0.05)

        if cust_profile:
            st.info(
                f"**Active Shopper**: {cust_profile['name']} (`{cust_profile['loyalty_tier']}`) | "
                f"**Preferred**: {cust_profile['preferred_category']} | "
                f"**Past Purchases**: {cust_profile['purchased_categories']}"
            )

        recs = recommender.recommend(
            customer_id=sel_cid,
            category=None if sel_cat == "All Categories" else sel_cat,
            max_budget=max_budget,
            min_rating=min_rating,
            search_query=search_q.strip() or None,
            preference_tags=pref_tags or None,
            in_stock_only=in_stock_only,
            top_k=6,
            w_content=w_content,
            w_collab=w_collab,
            w_rating=w_rating,
        )

        st.markdown(f"### ✨ Recommended Products ({len(recs)} results)")
        if not recs:
            st.warning(
                "No products match your current filters. Try raising the maximum budget, "
                "clearing keyword filters, or lowering the minimum rating."
            )
        else:
            for i in range(0, len(recs), 2):
                cols = st.columns(2)
                for j in range(2):
                    if i + j < len(recs):
                        item = recs[i + j]
                        stock_badge = (
                            f"<span class='pill-green'>In Stock ({item['stock']})</span>"
                            if item["stock"] > 0
                            else "<span class='pill-red'>Out of Stock</span>"
                        )
                        with cols[j]:
                            st.markdown(
                                f"""
                                <div class="product-card">
                                    <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
                                        <span style="font-weight:700; font-size:1.08rem; color:#0F172A;">#{item['rank']} {item['name']}</span>
                                        <span class="pill-blue">{item['match_score_pct']}% Match</span>
                                    </div>
                                    <div style="margin-top:6px; font-size:0.86rem; color:#64748B;">
                                        <b>{item['brand']}</b> • {item['category']} • ⭐ {item['rating']} ({item['reviews_count']} reviews) • {stock_badge}
                                    </div>
                                    <div style="margin-top:8px; font-size:0.9rem; color:#334155;">{item['description']}</div>
                                    <div style="margin-top:10px; display:flex; justify-content:space-between; align-items:center;">
                                        <span style="font-size:1.25rem; font-weight:800; color:#0F172A;">₹{item['price']:,.2f}</span>
                                        <span style="font-size:0.78rem; color:#64748B;">
                                            Content {item['content_pct']:.0f}% • Collab {item['collab_pct']:.0f}% • Quality {item['quality_pct']:.0f}%
                                        </span>
                                    </div>
                                    <div class="xai-panel">
                                        <b>Explainable AI Justification</b><br>
                                        {"<br>".join(f"• {exp}" for exp in item["explanations"])}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

    with mode_tab2:
        st.markdown("Select any catalog product to discover content-similar alternatives via TF-IDF cosine similarity.")
        prod_opts = [f"{r['product_id']} — {r['name']} ({r['category']})" for _, r in products_df.iterrows()]
        selected_ref = st.selectbox("Reference Product", prod_opts)
        ref_pid = selected_ref.split(" — ")[0]
        sim_items = recommender.find_similar_products(ref_pid, top_k=4)
        s_cols = st.columns(2)
        for idx, sim in enumerate(sim_items):
            with s_cols[idx % 2]:
                st.markdown(
                    f"""
                    <div class="product-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span style="font-weight:700; color:#0F172A;">{sim['name']}</span>
                            <span class="pill-blue">{sim['similarity_pct']}% Similar</span>
                        </div>
                        <div style="font-size:0.86rem; color:#64748B; margin-top:4px;">
                            {sim['brand']} • {sim['category']} • ⭐ {sim['rating']} • ₹{sim['price']:,.2f}
                        </div>
                        <div class="xai-panel">{sim['reason']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# -------------------------------------------------------------------------------------------------
# PAGE 3: AI CUSTOMER SUPPORT CHATBOT & TICKETING
# -------------------------------------------------------------------------------------------------
elif active_page == "💬 AI Customer Support":
    render_page_header(
        title="AI Customer Support Assistant",
        subtitle="Local Intent NLU Engine with Live SQLite Order Tracking, Catalog Search & Ticket Escalation",
        badge="Conversational Support",
    )

    chatbot = get_chatbot()
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I am the **RetailMind AI Support Assistant**. I run locally on our SQLite database and can:\n"
                    "- Track any order (`ORD-1001` through `ORD-1150`) or customer (`CUST-1001`)\n"
                    "- Search live product inventory & pricing\n"
                    "- Answer return, refund, shipping, payment/EMI, and cancellation policies\n"
                    "- Escalate unresolved issues to a formal support ticket"
                ),
            }
        ]

    chat_col, ticket_col = st.columns([1.35, 0.85])

    with chat_col:
        st.markdown("##### Quick Test Prompts")
        chip_prompt = None
        qa1, qa2 = st.columns(2)
        if qa1.button("📦 Track ORD-1002", width="stretch"):
            chip_prompt = "Where is my order ORD-1002?"
        if qa2.button("🎧 Find Headphones", width="stretch"):
            chip_prompt = "Do you have wireless headphones in stock?"
        qb1, qb2 = st.columns(2)
        if qb1.button("🔄 30-Day Return Policy", width="stretch"):
            chip_prompt = "What is your return and refund policy?"
        if qb2.button("💳 Payment & UPI/EMI", width="stretch"):
            chip_prompt = "What payment methods and UPI options do you support?"

        chat_box = st.container(height=420)
        with chat_box:
            for msg in st.session_state.chat_messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        user_prompt = st.chat_input("Ask about an order (e.g. ORD-1005), product, shipping, or returns...")
        active_query = chip_prompt or user_prompt
        if active_query:
            st.session_state.chat_messages.append({"role": "user", "content": active_query})
            reply_payload = chatbot.respond(active_query, session_id="streamlit_user")
            st.session_state.chat_messages.append({"role": "assistant", "content": reply_payload["reply"]})
            st.rerun()

        if st.button("🗑️ Reset Conversation"):
            st.session_state.chat_messages = st.session_state.chat_messages[:1]
            st.rerun()

        st.caption(
            "Transparency Note: Powered by deterministic NLU intent rules + live SQLite queries. "
            "No external LLM API is simulated or required."
        )

    with ticket_col:
        st.markdown("##### 🎫 Create Support Ticket")
        with st.form("support_ticket_form", clear_on_submit=True):
            t_name = st.text_input("Customer Name *", placeholder="e.g. Aarav Sharma")
            t_email = st.text_input("Email Address *", placeholder="e.g. aarav@example.com")
            t_order = st.text_input("Order ID (Optional)", placeholder="e.g. ORD-1002")
            t_cat = st.selectbox(
                "Issue Category",
                ["Order Tracking", "Delivery Delay", "Return & Refund", "Payment & Billing", "Product Inquiry"],
            )
            t_priority = st.selectbox("Priority", ["Low", "Medium", "High"])
            t_subject = st.text_input("Subject *", placeholder="Brief issue summary")
            t_desc = st.text_area("Details *", placeholder="Describe how we can help...", height=90)
            submitted = st.form_submit_button("Submit Support Ticket", width="stretch", type="primary")

            if submitted:
                if not t_name.strip() or "@" not in t_email or not t_subject.strip() or not t_desc.strip():
                    st.error("Please fill in your name, a valid email address, subject, and details.")
                else:
                    created = create_support_ticket(
                        customer_name=t_name,
                        customer_email=t_email,
                        order_id=t_order,
                        issue_category=t_cat,
                        priority=t_priority,
                        subject=t_subject,
                        description=t_desc,
                    )
                    st.success(f"Ticket `{created['ticket_id']}` created and saved to SQLite!")

        st.markdown("##### Recent Support Queue")
        tickets_df = get_support_tickets(limit=5)
        if not tickets_df.empty:
            st.dataframe(
                tickets_df[["ticket_id", "issue_category", "priority", "status", "created_at"]],
                width="stretch",
                hide_index=True,
                height=190,
            )


# -------------------------------------------------------------------------------------------------
# PAGE 4: ADAPTIVE DYNAMIC PRICING ENGINE
# -------------------------------------------------------------------------------------------------
elif active_page == "📈 Dynamic Pricing Engine":
    render_page_header(
        title="Adaptive Dynamic Pricing Engine",
        subtitle="Multi-Signal Market Elasticity with Surge Caps, Floor Bounds, and Essential Goods Protection",
        badge="Ethical Pricing Simulation",
    )

    pricing_engine = get_pricing_engine()
    sim_tab, batch_tab = st.tabs(["🎛️ Single-SKU Price Simulator", "📊 Portfolio Pricing Audit"])

    with sim_tab:
        col_sim, col_out = st.columns([1.05, 0.95])
        with col_sim:
            prod_options = [
                f"{r['product_id']} — {r['name']} (Base ₹{r['base_price']:,.0f}, Stock {r['stock']})"
                for _, r in products_df.iterrows()
            ]
            sel_str = st.selectbox("Select Catalog Product", prod_options)
            sel_pid = sel_str.split(" — ")[0]
            prod = products_df[products_df["product_id"] == sel_pid].iloc[0]

            demand_sig = st.slider("Real-Time Demand Index (0.50 = Neutral)", 0.0, 1.0, 0.75, 0.05)
            stock_units = st.number_input("Available Inventory (Units)", 0, 250, int(prod["stock"]), 1)
            comp_price = st.number_input(
                "Competitor Market Benchmark (₹)",
                min_value=100.0,
                max_value=200000.0,
                value=float(prod["competitor_price"] or prod["base_price"]),
                step=100.0,
            )

            with st.expander("🛡️ Ethical Safeguards & Policy Controls", expanded=True):
                is_essential = st.checkbox(
                    "Essential Product Protection (Exempt from surge pricing)",
                    value=bool(prod["is_essential"]),
                )
                max_surge = st.slider("Max Surge Cap (+%)", 0.05, 0.50, 0.25, 0.05)
                max_disc = st.slider("Max Floor Markdown (-%)", 0.05, 0.40, 0.20, 0.05)
                save_log = st.checkbox("Record calculation to SQLite Audit Log", value=False)

            pricing_engine.max_surge_pct = max_surge
            pricing_engine.max_discount_pct = max_disc

            res = pricing_engine.calculate_price(
                base_price=float(prod["base_price"]),
                demand_signal=demand_sig,
                stock_units=int(stock_units),
                competitor_price=float(comp_price),
                product_rating=float(prod["rating"]),
                units_sold_30d=int(prod["units_sold_30d"]),
                cost_price=float(prod["cost_price"]),
                is_essential=is_essential,
                product_id=sel_pid,
                save_to_log=save_log,
            )

        with col_out:
            diff_color = "#15803D" if res["price_diff"] <= 0 else "#B91C1C"
            st.markdown(
                f"""
                <div class="product-card">
                    <div class="kpi-label">Suggested Adaptive Price ({prod['name']})</div>
                    <div style="display:flex; align-items:baseline; gap:14px; margin-top:0.35rem;">
                        <span style="font-size:2rem; font-weight:800; color:#0F172A;">₹{res['suggested_price']:,.2f}</span>
                        <span style="font-size:1rem; font-weight:700; color:{diff_color};">
                            {res['price_diff']:+,.2f} ({res['price_diff_pct']:+.1f}% vs Base ₹{res['base_price']:,.2f})
                        </span>
                    </div>
                    <div style="font-size:0.84rem; color:#64748B; margin-top:6px;">
                        Category: {prod['category']} • 30d Sales: {int(prod['units_sold_30d'])} units • Rating: ⭐ {prod['rating']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if res["bounded_flag"]:
                st.markdown(
                    f"<div class='guardrail-panel'>🛡️ <b>Ethical Safeguard Triggered:</b> {res['bounded_reason']}</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.success("Policy Check Passed: Within surge/floor limits & zero demographic discrimination.")

            st.markdown(f"**Transparent Rationale:** {res['explanation']}")

            sig_df = pd.DataFrame(
                [
                    {"Signal": "Demand Elasticity", "Impact (₹)": res["demand_impact_inr"]},
                    {"Signal": "Inventory Scarcity", "Impact (₹)": res["scarcity_impact_inr"]},
                    {"Signal": "Competitor Gap", "Impact (₹)": res["comp_impact_inr"]},
                    {"Signal": "Rating & Velocity", "Impact (₹)": res["rating_impact_inr"]},
                ]
            )
            fig_sig = px.bar(
                sig_df,
                x="Impact (₹)",
                y="Signal",
                orientation="h",
                color="Impact (₹)",
                color_continuous_scale="RdYlGn_r",
                title="Price Component Breakdown (₹)",
            )
            fig_sig.update_layout(template="plotly_white", height=240, margin=dict(l=15, r=15, t=40, b=15))
            st.plotly_chart(fig_sig, width="stretch")

        st.markdown("---")
        curve_df = pricing_engine.simulate_price_curve(
            base_price=float(prod["base_price"]),
            stock_units=int(stock_units),
            competitor_price=float(comp_price),
            product_rating=float(prod["rating"]),
            is_essential=is_essential,
        )
        fig_curve = px.line(
            curve_df,
            x="Demand Index",
            y="Suggested Price (₹)",
            markers=True,
            title=f"Demand Elasticity Curve — {prod['name']}",
        )
        fig_curve.add_hline(y=float(prod["base_price"]), line_dash="dash", line_color="#64748B", annotation_text="Base")
        fig_curve.add_hline(y=float(prod["base_price"]) * (1 + max_surge), line_dash="dot", line_color="#DC2626", annotation_text="Surge Cap")
        fig_curve.add_hline(y=float(prod["base_price"]) * (1 - max_disc), line_dash="dot", line_color="#16A34A", annotation_text="Floor Cap")
        fig_curve.update_layout(template="plotly_white", height=350)
        st.plotly_chart(fig_curve, width="stretch")

    with batch_tab:
        sim_demand = st.slider("Simulated Market Demand Scenario", 0.0, 1.0, 0.70, 0.05, key="batch_demand")
        batch_rows = []
        for _, r in products_df.iterrows():
            out = pricing_engine.calculate_price(
                base_price=float(r["base_price"]),
                demand_signal=sim_demand,
                stock_units=int(r["stock"]),
                competitor_price=float(r["competitor_price"]),
                product_rating=float(r["rating"]),
                units_sold_30d=int(r["units_sold_30d"]),
                cost_price=float(r["cost_price"]),
                is_essential=bool(r["is_essential"]),
            )
            batch_rows.append(
                {
                    "Product ID": r["product_id"],
                    "Product": r["name"],
                    "Category": r["category"],
                    "Stock": int(r["stock"]),
                    "Essential": "Protected" if r["is_essential"] else "Standard",
                    "Original (₹)": out["base_price"],
                    "Suggested (₹)": out["suggested_price"],
                    "Change (%)": out["price_diff_pct"],
                    "Safeguard": "Active" if out["bounded_flag"] else "Normal",
                }
            )
        batch_df = pd.DataFrame(batch_rows)
        st.dataframe(
            batch_df.style.format({"Original (₹)": "₹{:,.2f}", "Suggested (₹)": "₹{:,.2f}", "Change (%)": "{:+.1f}%"}),
            width="stretch",
            hide_index=True,
        )


# -------------------------------------------------------------------------------------------------
# PAGE 5: CUSTOMER PURCHASE INTENT PREDICTION & ML EVALUATION
# -------------------------------------------------------------------------------------------------
elif active_page == "🤖 Purchase Intent Prediction":
    render_page_header(
        title="Customer Purchase Intent Prediction",
        subtitle="Real-Time ML Inference & Stratified 80/20 Evaluation across Logistic Regression, Random Forest, XGBoost & Hybrid Ensemble",
        badge="Machine Learning Suite",
    )

    exp_payload = load_experimental_metrics()
    tab_live, tab_eval = st.tabs(["🔮 Live Purchase Intent Predictor", "🔬 Training Metrics, ROC & Confusion Matrices"])

    with tab_live:
        st.markdown("Configure customer session and behavioral signals to predict conversion probability across all 4 trained models.")
        with st.form("purchase_predict_form"):
            p1, p2, p3 = st.columns(3)
            with p1:
                pages_viewed = st.slider("Pages Viewed", 1, 25, 9)
                time_on_site = st.slider("Time on Site (min)", 0.5, 45.0, 11.5, 0.5)
                cart_adds = st.slider("Cart Additions", 0, 8, 2)
                prev_purchases = st.slider("Previous Purchases", 0, 20, 4)
            with p2:
                aov = st.number_input("Avg Order Value (₹)", 500.0, 20000.0, 3500.0, 250.0)
                discount_pct = st.select_slider("Discount Offered (%)", options=[0, 5, 10, 15, 20, 25, 30], value=15)
                loyalty_map = {"Bronze (1)": 1, "Silver (2)": 2, "Gold (3)": 3, "Platinum (4)": 4}
                loyalty_lbl = st.selectbox("Loyalty Tier", list(loyalty_map.keys()), index=2)
                email_ctr = st.slider("Email Click Rate", 0.0, 1.0, 0.42, 0.02)
            with p3:
                days_last = st.slider("Days Since Last Visit", 0, 90, 8)
                price_sens = st.slider("Price Sensitivity", 0.1, 1.0, 0.55, 0.05)
                chatbot_eng = st.checkbox("Engaged Support Chatbot", value=True)
            run_pred = st.form_submit_button("Predict Purchase Intent", width="stretch", type="primary")

        features = {
            "pages_viewed": pages_viewed,
            "time_on_site_min": time_on_site,
            "cart_additions": cart_adds,
            "previous_purchases": prev_purchases,
            "avg_order_value": aov,
            "discount_offered_pct": discount_pct,
            "loyalty_score": loyalty_map[loyalty_lbl],
            "email_click_rate": email_ctr,
            "chatbot_engaged": 1 if chatbot_eng else 0,
            "price_sensitivity": price_sens,
            "days_since_last_visit": days_last,
        }
        pred_result = predict_purchase_intent(features)
        r1, r2 = st.columns([0.9, 1.4])
        with r1:
            is_pos = pred_result["ensemble_class"] == 1
            badge_cls = "pill-green" if is_pos else "pill-amber"
            st.markdown(
                f"""
                <div class="product-card">
                    <div class="kpi-label">Hybrid Ensemble Prediction</div>
                    <div style="font-size:2.1rem; font-weight:800; color:#0F172A; margin:0.3rem 0;">
                        {pred_result['ensemble_probability_pct']:.1f}%
                    </div>
                    <span class="{badge_cls}">{pred_result['ensemble_prediction']}</span>
                    <div style="font-size:0.85rem; color:#64748B; margin-top:0.75rem;">
                        Soft-voting probability combining Logistic Regression, Random Forest, and XGBoost.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with r2:
            pred_df = pd.DataFrame(pred_result["model_breakdown"])
            fig_p = px.bar(
                pred_df,
                x="probability_pct",
                y="model",
                orientation="h",
                color="probability_pct",
                range_x=[0, 100],
                color_continuous_scale="Blues",
                title="Model-by-Model Purchase Probability (%)",
                labels={"probability_pct": "Probability (%)", "model": "Model"},
            )
            fig_p.update_layout(template="plotly_white", height=250, margin=dict(l=15, r=15, t=40, b=15))
            st.plotly_chart(fig_p, width="stretch")

    with tab_eval:
        top_btn_col, meta_col = st.columns([1, 3.5])
        with top_btn_col:
            if st.button("🔄 Retrain ML Pipeline", width="stretch"):
                with st.spinner("Training LR, RF, XGBoost, and Hybrid Ensemble..."):
                    exp_payload = train_and_evaluate(random_seed=APP_CONFIG.ml_random_seed)
                st.success("Models retrained and evaluation reports updated!")
                st.rerun()
        with meta_col:
            if exp_payload:
                st.caption(
                    f"**Dataset**: `{exp_payload['dataset_name']}` ({exp_payload['total_samples']} total, "
                    f"{exp_payload['test_samples']} test) | **Protocol**: `{exp_payload['split_ratio']}` | "
                    f"**Positive Class Rate**: `{exp_payload['positive_rate_pct']}%`"
                )

        if exp_payload:
            metrics_df = pd.DataFrame(exp_payload["metrics"])
            render_kpi_grid(
                [
                    (
                        row["model"],
                        f"{row['accuracy']:.1f}% Acc",
                        f"F1 {row['f1_score']:.1f}% • AUC {row['roc_auc']:.1f}%",
                    )
                    for _, row in metrics_df.iterrows()
                ]
            )

            st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)
            c1, c2 = st.columns([1.25, 0.85])
            with c1:
                st.plotly_chart(
                    plot_metrics_comparison_chart(metrics_df, "Experimental Metrics Comparison"),
                    width="stretch",
                )
            with c2:
                st.plotly_chart(
                    plot_radar_comparison(metrics_df, "Multi-Metric Balance"),
                    width="stretch",
                )

            st.dataframe(
                metrics_df.style.format(
                    {
                        "accuracy": "{:.2f}%",
                        "precision": "{:.2f}%",
                        "recall": "{:.2f}%",
                        "f1_score": "{:.2f}%",
                        "roc_auc": "{:.2f}%",
                    }
                ).highlight_max(subset=["accuracy", "precision", "recall", "f1_score", "roc_auc"], color="#DCFCE7"),
                width="stretch",
                hide_index=True,
            )

            roc_col, fi_col = st.columns(2)
            with roc_col:
                if exp_payload.get("roc_curves"):
                    st.plotly_chart(plot_roc_curves(exp_payload["roc_curves"], metrics_df), width="stretch")
            with fi_col:
                fi_dict = load_feature_importances()
                if fi_dict:
                    fi_model = st.selectbox("Feature Importance Model", list(fi_dict.keys()))
                    st.plotly_chart(plot_feature_importance_chart(fi_model, fi_dict[fi_model]), width="stretch")

            cm_dict = load_confusion_matrices()
            if cm_dict:
                st.markdown("### 🧩 Confusion Matrix & Classification Report")
                cm_choice = st.selectbox("Select Model", list(cm_dict.keys()))
                cm_l, cm_r = st.columns([1.05, 0.95])
                with cm_l:
                    st.plotly_chart(plot_confusion_matrix_heatmap(cm_choice, cm_dict[cm_choice]), width="stretch")
                with cm_r:
                    cm = cm_dict[cm_choice]
                    st.markdown(
                        f"""
                        - **True Negatives (TN)**: `{cm['tn']}`
                        - **False Positives (FP)**: `{cm['fp']}`
                        - **False Negatives (FN)**: `{cm['fn']}`
                        - **True Positives (TP)**: `{cm['tp']}`
                        """
                    )
                    rep = exp_payload.get("classification_reports", {}).get(cm_choice)
                    if rep:
                        rep_rows = [
                            {
                                "Class": cls_name,
                                "Precision": round(vals["precision"] * 100, 2),
                                "Recall": round(vals["recall"] * 100, 2),
                                "F1-Score": round(vals["f1-score"] * 100, 2),
                                "Support": int(vals["support"]),
                            }
                            for cls_name, vals in rep.items()
                            if isinstance(vals, dict) and "precision" in vals
                        ]
                        st.dataframe(pd.DataFrame(rep_rows), width="stretch", hide_index=True)


# -------------------------------------------------------------------------------------------------
# PAGE 6: RETAIL ANALYTICS
# -------------------------------------------------------------------------------------------------
elif active_page == "📊 Retail Analytics":
    render_page_header(
        title="Interactive Retail & E-Commerce Analytics",
        subtitle="Revenue Trends, Category Performance, Top Products, Customer Segmentation, Inventory Health & Exportable Reports",
        badge="Business Intelligence",
    )

    # Interactive Filters
    tx_work = transactions_df.copy()
    tx_work["tx_dt"] = pd.to_datetime(tx_work["transaction_date"])
    min_d, max_d = tx_work["tx_dt"].min().date(), tx_work["tx_dt"].max().date()

    f1, f2, f3 = st.columns([1.2, 1.2, 1.0])
    with f1:
        date_range = st.date_input("Transaction Date Range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    with f2:
        cat_choices = sorted(products_df["category"].unique().tolist())
        sel_cats = st.multiselect("Filter Categories", cat_choices, default=cat_choices)
    with f3:
        tier_choices = ["Bronze", "Silver", "Gold", "Platinum"]
        sel_tiers = st.multiselect("Customer Loyalty Tiers", tier_choices, default=tier_choices)

    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_d, end_d = date_range
    else:
        start_d, end_d = min_d, max_d

    cust_ids_allowed = set(customers_df[customers_df["loyalty_tier"].isin(sel_tiers)]["customer_id"])
    filtered_tx = tx_work[
        (tx_work["tx_dt"].dt.date >= start_d)
        & (tx_work["tx_dt"].dt.date <= end_d)
        & (tx_work["category"].isin(sel_cats))
        & (tx_work["customer_id"].isin(cust_ids_allowed))
    ].copy()

    if filtered_tx.empty:
        st.warning("No transactions match the selected filter criteria. Adjust date range, categories, or loyalty tiers.")
    else:
        # Filtered Summary Strip
        render_kpi_grid(
            [
                ("Filtered Revenue", f"₹{filtered_tx['total_amount'].sum():,.0f}", f"{len(filtered_tx)} transactions"),
                ("Units Sold", f"{int(filtered_tx['quantity'].sum()):,}", "Across selected SKUs"),
                ("Active Buyers", f"{filtered_tx['customer_id'].nunique()}", "Unique customers"),
                ("Average Ticket", f"₹{filtered_tx['total_amount'].mean():,.0f}", "Per transaction"),
            ]
        )

        st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

        # Monthly Revenue + Category Performance
        r_col1, r_col2 = st.columns([1.2, 1.0])
        monthly_f = build_monthly_revenue_trend(filtered_tx)
        with r_col1:
            fig_m = px.bar(
                monthly_f,
                x="month",
                y="revenue",
                text_auto=".2s",
                title="Monthly Revenue Performance (₹)",
                color_discrete_sequence=["#2563EB"],
            )
            fig_m.update_layout(template="plotly_white", height=350)
            st.plotly_chart(fig_m, width="stretch")

        cat_f = build_category_performance(filtered_tx, products_df)
        with r_col2:
            fig_cp = px.bar(
                cat_f,
                x="revenue",
                y="category",
                orientation="h",
                color="avg_rating",
                color_continuous_scale="Blues",
                title="Category Revenue & Average Rating",
            )
            fig_cp.update_layout(template="plotly_white", height=350)
            st.plotly_chart(fig_cp, width="stretch")

        # Top Products + Payment/Device Patterns
        p_col1, p_col2 = st.columns([1.15, 0.85])
        top_prods = build_top_products(filtered_tx, products_df, top_n=10)
        with p_col1:
            st.markdown("#### 🏆 Top 10 Revenue-Generating Products")
            st.dataframe(
                top_prods[["name", "category", "units_sold", "revenue", "rating", "stock"]].style.format(
                    {"revenue": "₹{:,.2f}", "rating": "{:.1f}★"}
                ),
                width="stretch",
                hide_index=True,
            )

        with p_col2:
            st.markdown("#### 💳 Payment Method & Channel Mix")
            pay_df = filtered_tx.groupby("payment_method", as_index=False)["total_amount"].sum()
            fig_pay = px.pie(
                pay_df,
                names="payment_method",
                values="total_amount",
                hole=0.45,
                title="Revenue by Payment Method",
            )
            fig_pay.update_layout(template="plotly_white", height=310, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig_pay, width="stretch")

        # Customer Segmentation + Inventory Health
        s_col1, s_col2 = st.columns(2)
        seg_df = build_customer_segmentation(customers_df[customers_df["loyalty_tier"].isin(sel_tiers)])
        with s_col1:
            fig_seg = px.scatter(
                seg_df,
                x="total_orders",
                y="lifetime_spend",
                color="segment",
                hover_data=["name", "loyalty_tier", "preferred_category"],
                title="Customer Value Segmentation (Orders vs Lifetime Spend)",
                labels={"total_orders": "Total Orders", "lifetime_spend": "Lifetime Spend (₹)"},
            )
            fig_seg.update_layout(template="plotly_white", height=360)
            st.plotly_chart(fig_seg, width="stretch")

        inv_df = build_inventory_health(products_df[products_df["category"].isin(sel_cats)])
        with s_col2:
            inv_counts = inv_df["stock_status"].value_counts().reset_index()
            inv_counts.columns = ["Stock Status", "SKUs"]
            fig_inv = px.bar(
                inv_counts,
                x="Stock Status",
                y="SKUs",
                color="Stock Status",
                title="Inventory Health Distribution",
            )
            fig_inv.update_layout(template="plotly_white", height=360, showlegend=False)
            st.plotly_chart(fig_inv, width="stretch")

        # Downloadable Reports Section
        st.markdown("---")
        st.markdown("### 📥 Export Analytics Reports")
        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button(
                "⬇️ Download Filtered Transactions (CSV)",
                data=filtered_tx.drop(columns=["tx_dt"]).to_csv(index=False).encode("utf-8"),
                file_name="retail_filtered_transactions.csv",
                mime="text/csv",
                width="stretch",
            )
        with d2:
            st.download_button(
                "⬇️ Download Inventory Health Report (CSV)",
                data=inv_df.to_csv(index=False).encode("utf-8"),
                file_name="retail_inventory_health.csv",
                mime="text/csv",
                width="stretch",
            )
        with d3:
            summary_json = json.dumps(
                {
                    "date_range": [str(start_d), str(end_d)],
                    "total_revenue_inr": round(float(filtered_tx["total_amount"].sum()), 2),
                    "total_transactions": int(len(filtered_tx)),
                    "category_breakdown": cat_f.to_dict(orient="records"),
                },
                indent=2,
            )
            st.download_button(
                "⬇️ Download Executive Summary (JSON)",
                data=summary_json.encode("utf-8"),
                file_name="retail_executive_summary.json",
                mime="application/json",
                width="stretch",
            )


# -------------------------------------------------------------------------------------------------
# PAGE 7: RESEARCH PAPER VS EXPERIMENTAL RESULTS & AUDIT
# -------------------------------------------------------------------------------------------------
elif active_page == "📑 Research & Model Audit":
    render_page_header(
        title="Research Paper vs. Experimental Results",
        subtitle="Transparent Academic Comparison: Prajapati et al. (2024) Table I Benchmarks vs. Independent Synthetic Run",
        badge="Academic Integrity & Provenance",
    )

    st.warning(
        "🛡️ **Research Provenance Policy**: Published paper results (Prajapati et al., 2024, Table I) were "
        "reported on a proprietary dataset whose exact size and splits are not publicly released. Our experimental "
        "results below are measured independently on our transparent 3,200-sample synthetic dataset (`seed=42`). "
        "No metrics are hardcoded or artificially matched."
    )

    comp_df = build_paper_vs_experimental_comparison()
    st.markdown("### 📋 Side-by-Side Performance Benchmark")
    st.dataframe(
        comp_df.style.format(
            {
                "Paper Accuracy (%)": "{:.1f}%",
                "Our Accuracy (%)": "{:.2f}%",
                "Diff Acc (%)": "{:+.2f}%",
                "Paper F1 (%)": "{:.1f}%",
                "Our F1 (%)": "{:.2f}%",
                "Diff F1 (%)": "{:+.2f}%",
                "Paper Precision (%)": "{:.1f}%",
                "Our Precision (%)": "{:.2f}%",
                "Paper Recall (%)": "{:.1f}%",
                "Our Recall (%)": "{:.2f}%",
                "Our ROC-AUC (%)": "{:.2f}%",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        paper_df = pd.DataFrame(PAPER_REPORTED_RESULTS)
        fig_paper = px.bar(
            paper_df,
            x="model",
            y=["accuracy", "f1_score"],
            barmode="group",
            title="Paper Benchmarks (Table I)",
            color_discrete_sequence=["#F59E0B", "#D97706"],
        )
        fig_paper.update_layout(yaxis=dict(range=[50, 102]), template="plotly_white", height=360)
        st.plotly_chart(fig_paper, width="stretch")

    with c2:
        exp_payload = load_experimental_metrics()
        if exp_payload:
            exp_df = pd.DataFrame(exp_payload["metrics"])
            fig_exp = px.bar(
                exp_df,
                x="model",
                y=["accuracy", "f1_score"],
                barmode="group",
                title="Experimental Run (Synthetic Dataset)",
                color_discrete_sequence=["#2563EB", "#0EA5E9"],
            )
            fig_exp.update_layout(yaxis=dict(range=[50, 102]), template="plotly_white", height=360)
            st.plotly_chart(fig_exp, width="stretch")

    st.markdown("### 📑 Systematic Implementation Audit")
    audit_rows = [
        {
            "Dimension": "Four-Layer Architecture",
            "Paper Scope": "Acquisition, Cloud/DBMS, AI/ML Layer, Presentation UI (Fig. 1)",
            "Platform Implementation": "SQLite DBMS + modular Python AI engines + Streamlit SaaS dashboard",
            "Status": "Implemented",
        },
        {
            "Dimension": "Personalized Recommendation",
            "Paper Scope": "Hybrid Content + Collaborative Filtering (Section IV-B)",
            "Platform Implementation": "TF-IDF Cosine Similarity + behavioral peer-affinity + XAI breakdown",
            "Status": "Implemented",
        },
        {
            "Dimension": "Conversational Support",
            "Paper Scope": "Automated retail support assistant (Section IV-B)",
            "Platform Implementation": "Local rule + intent NLU + SQLite order/catalog lookup + ticketing (no fake LLM)",
            "Status": "Implemented (Local NLU)",
        },
        {
            "Dimension": "Dynamic Pricing & Ethics",
            "Paper Scope": "Demand/market pricing with fairness safeguards (Section IV-B & VII-B)",
            "Platform Implementation": "Multi-signal elasticity with +25% surge cap, -20% floor, essential protection",
            "Status": "Implemented (Simulation)",
        },
        {
            "Dimension": "Purchase Prediction ML",
            "Paper Scope": "LR, RF, XGBoost, and Proposed Hybrid Model (Table I)",
            "Platform Implementation": "Stratified 80/20 pipeline + soft-voting LR/RF/XGB ensemble + live inference",
            "Status": "Implemented",
        },
        {
            "Dimension": "Dataset Provenance",
            "Paper Scope": "Proprietary retail transactions (unpublished)",
            "Platform Implementation": "Deterministic synthetic demonstration generator (40 SKUs, 250 customers, 800 tx, 3,200 ML rows)",
            "Status": "Synthetic Demo Data",
        },
    ]
    st.dataframe(pd.DataFrame(audit_rows), width="stretch", hide_index=True)


# -------------------------------------------------------------------------------------------------
# PAGE 8: DATABASE & INVENTORY EXPLORER
# -------------------------------------------------------------------------------------------------
elif active_page == "🗄️ Data & Inventory Explorer":
    render_page_header(
        title="Relational Database & Inventory Explorer",
        subtitle="Inspect Live SQLite Tables: Products, Customers, Orders, Transactions, Pricing Logs & Support Tickets",
        badge="SQLite DBMS Inspector",
    )

    t1, t2, t3, t4, t5, t6 = st.tabs(
        ["📦 Products", "👥 Customers", "🚚 Orders", "💳 Transactions", "📈 Pricing Audit Logs", "🎫 Support Tickets"]
    )

    with t1:
        cat_f = st.selectbox("Category", ["All"] + sorted(products_df["category"].unique().tolist()))
        df_p = products_df if cat_f == "All" else products_df[products_df["category"] == cat_f]
        st.dataframe(df_p, width="stretch", hide_index=True)

    with t2:
        tier_f = st.selectbox("Loyalty Tier", ["All", "Bronze", "Silver", "Gold", "Platinum"])
        df_c = customers_df if tier_f == "All" else customers_df[customers_df["loyalty_tier"] == tier_f]
        st.dataframe(df_c, width="stretch", hide_index=True)

    with t3:
        status_f = st.selectbox("Order Status", ["All"] + sorted(orders_df["status"].unique().tolist()))
        df_o = orders_df if status_f == "All" else orders_df[orders_df["status"] == status_f]
        st.dataframe(df_o, width="stretch", hide_index=True)

    with t4:
        st.dataframe(transactions_df.head(200), width="stretch", hide_index=True)

    with t5:
        logs_df = get_pricing_history(limit=50)
        if logs_df.empty:
            st.info("No pricing logs recorded yet. Enable 'Record calculation to SQLite Audit Log' in Dynamic Pricing.")
        else:
            st.dataframe(logs_df, width="stretch", hide_index=True)

    with t6:
        tkt_df = get_support_tickets(limit=50)
        if tkt_df.empty:
            st.info("No support tickets recorded yet.")
        else:
            st.dataframe(tkt_df, width="stretch", hide_index=True)


# Persistent Developer Attribution Footer across every page
render_footer()

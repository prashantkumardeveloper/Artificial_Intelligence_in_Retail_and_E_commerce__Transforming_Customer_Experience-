"""Reusable SaaS UI components, typography styles, branding cards, and footer."""

from __future__ import annotations

import streamlit as st

from src.config import APP_CONFIG, DEVELOPER_INFO


def inject_global_styles() -> None:
    """Inject refined SaaS CSS styling for cards, typography, badges, and footer."""
    st.markdown(
        """
        <style>
            .block-container {
                padding-top: 3.75rem;
                padding-bottom: 2.5rem;
                max-width: 1360px;
            }
            .kpi-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
                gap: 0.9rem;
                margin-bottom: 0.75rem;
            }
            .saas-header {
                margin-bottom: 1.25rem;
                padding-bottom: 0.9rem;
                border-bottom: 1px solid #E2E8F0;
            }
            .saas-badge {
                display: inline-block;
                font-size: 0.75rem;
                font-weight: 600;
                letter-spacing: 0.04em;
                text-transform: uppercase;
                color: #1D4ED8;
                background-color: #EFF6FF;
                border: 1px solid #BFDBFE;
                padding: 3px 10px;
                border-radius: 999px;
                margin-bottom: 0.45rem;
            }
            .saas-title {
                font-size: 1.95rem;
                font-weight: 800;
                color: #0F172A;
                line-height: 1.2;
                margin: 0;
            }
            .saas-subtitle {
                font-size: 0.98rem;
                color: #475569;
                margin-top: 0.35rem;
            }
            .kpi-card {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 1rem 1.15rem;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
                height: 100%;
            }
            .kpi-label {
                font-size: 0.78rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                color: #64748B;
            }
            .kpi-value {
                font-size: clamp(1.3rem, 1.8vw, 1.65rem);
                font-weight: 800;
                color: #0F172A;
                margin-top: 0.25rem;
                white-space: nowrap;
            }
            .kpi-delta {
                font-size: 0.82rem;
                color: #059669;
                font-weight: 600;
                margin-top: 0.2rem;
            }
            .product-card {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 1.15rem;
                margin-bottom: 1rem;
                box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            }
            .pill-blue {
                background-color: #DBEAFE;
                color: #1E40AF;
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.8rem;
                font-weight: 600;
            }
            .pill-amber {
                background-color: #FEF3C7;
                color: #92400E;
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.8rem;
                font-weight: 600;
            }
            .pill-green {
                background-color: #DCFCE7;
                color: #166534;
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.8rem;
                font-weight: 600;
            }
            .pill-red {
                background-color: #FEE2E2;
                color: #991B1B;
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.8rem;
                font-weight: 600;
            }
            .xai-panel {
                background-color: #F0FDF4;
                border-left: 4px solid #16A34A;
                border-radius: 6px;
                padding: 0.75rem 0.95rem;
                margin-top: 0.75rem;
                font-size: 0.87rem;
                color: #14532D;
            }
            .guardrail-panel {
                background-color: #FEF2F2;
                border-left: 4px solid #DC2626;
                border-radius: 6px;
                padding: 0.8rem 1rem;
                margin-top: 0.75rem;
                font-size: 0.88rem;
                color: #7F1D1D;
            }
            .insight-card {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-left: 4px solid #2563EB;
                border-radius: 8px;
                padding: 0.85rem 1rem;
                margin-bottom: 0.65rem;
            }
            .dev-card {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 12px;
                padding: 1.25rem 1.4rem;
                box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            }
            .dev-link {
                color: #2563EB !important;
                text-decoration: none;
                font-weight: 600;
            }
            .dev-link:hover {
                text-decoration: underline;
            }
            .app-footer {
                margin-top: 3rem;
                padding: 1.15rem 1.25rem;
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                display: flex;
                flex-wrap: wrap;
                justify-content: space-between;
                align-items: center;
                gap: 0.75rem;
                font-size: 0.86rem;
                color: #475569;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str, badge: str) -> None:
    """Render a consistent SaaS page header."""
    st.markdown(
        f"""
        <div class="saas-header">
            <div class="saas-badge">{badge}</div>
            <h1 class="saas-title">{title}</h1>
            <div class="saas-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, delta: str) -> None:
    """Render a structured KPI summary card."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_grid(items: list[tuple[str, str, str]]) -> None:
    """Render a responsive CSS-grid strip of KPI cards without Markdown code-block indentation."""
    cards_html = "".join(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-delta">{delta}</div>'
        f"</div>"
        for label, value, delta in items
    )
    st.markdown(f'<div class="kpi-grid">{cards_html}</div>', unsafe_allow_html=True)


def render_developer_support_section() -> None:
    """Render the mandatory Developer & Technical Support section with clickable links."""
    st.markdown("### 👨‍💻 Developer & Technical Support")
    col1, col2 = st.columns([1.3, 1.0])
    with col1:
        st.markdown(
            f"""
            <div class="dev-card">
                <div style="font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; color:#2563EB; font-weight:700;">
                    Platform Engineering & Research Lead
                </div>
                <div style="font-size:1.25rem; font-weight:800; color:#0F172A; margin-top:0.25rem;">
                    Developed by {DEVELOPER_INFO.name}
                </div>
                <div style="font-size:0.92rem; color:#475569; margin-top:0.2rem;">
                    {DEVELOPER_INFO.role} • {DEVELOPER_INFO.affiliation}
                </div>
                <hr style="margin:0.85rem 0; border:none; border-top:1px solid #E2E8F0;">
                <div style="font-size:0.93rem; color:#1E293B; line-height:1.8;">
                    📧 <b>Email Support:</b>
                    <a class="dev-link" href="{DEVELOPER_INFO.email_href}">{DEVELOPER_INFO.email}</a><br>
                    📞 <b>Mobile / WhatsApp:</b>
                    <a class="dev-link" href="{DEVELOPER_INFO.phone_href}">{DEVELOPER_INFO.phone}</a><br>
                    🔗 <b>Source Repository:</b>
                    <a class="dev-link" href="{DEVELOPER_INFO.github_repo}" target="_blank">GitHub Project Repository</a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="dev-card">
                <div style="font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; color:#059669; font-weight:700;">
                    Academic & Deployment Metadata
                </div>
                <div style="font-size:0.9rem; color:#334155; margin-top:0.5rem; line-height:1.65;">
                    <b>Platform:</b> {APP_CONFIG.app_name} v{APP_CONFIG.version}<br>
                    <b>Environment:</b> <code>{APP_CONFIG.app_env}</code><br>
                    <b>Research Basis:</b> {DEVELOPER_INFO.paper_citation}<br>
                    <b>Paper Title:</b> <i>{DEVELOPER_INFO.paper_title}</i><br>
                    <b>Data Mode:</b> Clearly labelled synthetic demonstration dataset
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer() -> None:
    """Render a persistent developer attribution and support footer across all views."""
    st.markdown(
        f"""
        <div class="app-footer">
            <div>
                <b>{APP_CONFIG.app_name}</b> v{APP_CONFIG.version} —
                <i>{DEVELOPER_INFO.paper_title}</i>
            </div>
            <div>
                Developed by <b>{DEVELOPER_INFO.name}</b> |
                <a class="dev-link" href="{DEVELOPER_INFO.email_href}">{DEVELOPER_INFO.email}</a> |
                <a class="dev-link" href="{DEVELOPER_INFO.phone_href}">{DEVELOPER_INFO.phone}</a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

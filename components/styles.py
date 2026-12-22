"""Custom SaaS dark-theme styling for EduEval AI."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
/* Global layout polish */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1320px;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1526 0%, #09101E 100%);
    border-right: 1px solid rgba(148, 163, 184, 0.14);
}

/* Hero banner */
.ee-hero {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.18) 0%, rgba(34, 211, 238, 0.10) 55%, rgba(16, 185, 129, 0.08) 100%);
    border: 1px solid rgba(99, 102, 241, 0.30);
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.25rem;
}
.ee-hero-title {
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #F8FAFC;
    margin: 0 0 0.35rem 0;
}
.ee-hero-sub {
    color: #CBD5E1;
    font-size: 0.98rem;
    margin: 0;
    line-height: 1.5;
}

/* Metric cards */
.ee-kpi {
    background: #131C31;
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 14px;
    padding: 1.05rem 1.2rem;
    transition: border-color 0.2s ease, transform 0.2s ease;
    height: 100%;
}
.ee-kpi:hover {
    border-color: rgba(99, 102, 241, 0.5);
    transform: translateY(-1px);
}
.ee-kpi-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    font-weight: 600;
    margin-bottom: 0.35rem;
}
.ee-kpi-value {
    font-size: 1.75rem;
    font-weight: 800;
    color: #F8FAFC;
    line-height: 1.15;
}
.ee-kpi-sub {
    font-size: 0.8rem;
    color: #94A3B8;
    margin-top: 0.25rem;
}

/* Content cards */
.ee-card {
    background: #131C31;
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 14px;
    padding: 1.2rem 1.35rem;
    margin-bottom: 1rem;
}
.ee-card-title {
    font-size: 1rem;
    font-weight: 700;
    color: #F1F5F9;
    margin-bottom: 0.45rem;
}
.ee-muted {
    color: #94A3B8;
    font-size: 0.88rem;
}

/* Status pills & badges */
.ee-badge {
    display: inline-block;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    margin-right: 0.35rem;
}
.ee-badge-live {
    background: rgba(16, 185, 129, 0.16);
    color: #34D399;
    border: 1px solid rgba(16, 185, 129, 0.4);
}
.ee-badge-demo {
    background: rgba(245, 158, 11, 0.16);
    color: #FBBF24;
    border: 1px solid rgba(245, 158, 11, 0.4);
}
.ee-badge-accent {
    background: rgba(99, 102, 241, 0.16);
    color: #A5B4FC;
    border: 1px solid rgba(99, 102, 241, 0.4);
}
.ee-badge-danger {
    background: rgba(239, 68, 68, 0.16);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.4);
}
.ee-badge-cyan {
    background: rgba(34, 211, 238, 0.14);
    color: #67E8F9;
    border: 1px solid rgba(34, 211, 238, 0.35);
}

/* Evidence quote box */
.ee-quote {
    background: rgba(15, 23, 42, 0.75);
    border-left: 3px solid #22D3EE;
    border-radius: 0 8px 8px 0;
    padding: 0.65rem 0.9rem;
    color: #E2E8F0;
    font-size: 0.9rem;
    font-style: italic;
    margin: 0.4rem 0 0.7rem 0;
}

/* Criterion score progress bar */
.ee-bar-track {
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.18);
    overflow: hidden;
    margin: 0.35rem 0 0.5rem 0;
}
.ee-bar-fill {
    height: 100%;
    border-radius: 999px;
}

/* Brand block in sidebar */
.ee-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding: 0.25rem 0 0.75rem 0;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
    margin-bottom: 0.9rem;
}
.ee-brand-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #6366F1, #22D3EE);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    color: #0B1120;
    font-size: 1.05rem;
}
.ee-brand-name {
    font-size: 1.12rem;
    font-weight: 800;
    color: #F8FAFC;
    line-height: 1.1;
}
.ee-brand-tag {
    font-size: 0.72rem;
    color: #94A3B8;
}

/* Architecture step chips */
.ee-flow-step {
    background: #131C31;
    border: 1px solid rgba(99, 102, 241, 0.28);
    border-radius: 12px;
    padding: 0.85rem 0.75rem;
    text-align: center;
    font-size: 0.83rem;
    font-weight: 600;
    color: #E2E8F0;
    height: 100%;
}
.ee-flow-num {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 800;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.18);
    border-radius: 999px;
    padding: 0.1rem 0.5rem;
    margin-bottom: 0.35rem;
}
</style>
"""


def inject_styles() -> None:
    """Inject global custom CSS into the Streamlit app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, subtitle: str = "", value_color: str = "#F8FAFC") -> None:
    """Render a polished KPI metric tile."""
    st.markdown(
        f"""
        <div class="ee-kpi">
            <div class="ee-kpi-label">{label}</div>
            <div class="ee-kpi-value" style="color:{value_color};">{value}</div>
            <div class="ee-kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str, badge_text: str = "") -> None:
    """Render a clean gradient page header banner."""
    badge_html = (
        f'<span class="ee-badge ee-badge-accent" style="margin-bottom:0.5rem;">{badge_text}</span>'
        if badge_text
        else ""
    )
    st.markdown(
        f"""
        <div class="ee-hero">
            {badge_html}
            <div class="ee-hero-title">{title}</div>
            <p class="ee-hero-sub">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

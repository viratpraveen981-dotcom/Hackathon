"""Sidebar navigation and status indicator for EduEval AI."""

from __future__ import annotations

import streamlit as st

from gemini_client import get_api_status

PAGES = [
    "Home Dashboard",
    "AI Tutor",
    "Evaluate Tutor",
    "Evaluation Report",
    "Analytics",
    "Evaluation History",
    "About Project",
]


def render_sidebar(total_evaluations: int, avg_score: float) -> str:
    """Render the navigation sidebar and return the selected page name."""
    api_status = get_api_status()

    with st.sidebar:
        st.markdown(
            """
            <div class="ee-brand">
                <div class="ee-brand-icon">EE</div>
                <div>
                    <div class="ee-brand-name">EduEval AI</div>
                    <div class="ee-brand-tag">AI Tutor Quality Platform</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Runtime mode badge
        if api_status["ready"]:
            st.markdown(
                f'<span class="ee-badge ee-badge-live">● Live Gemini Mode</span>'
                f'<div class="ee-muted" style="margin-top:0.3rem;font-size:0.75rem;">Model: <code>{api_status["model"]}</code></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="ee-badge ee-badge-demo">● Demo Mode Active</span>'
                '<div class="ee-muted" style="margin-top:0.3rem;font-size:0.75rem;">'
                'Synthetic benchmarks ready. Add <code>GEMINI_API_KEY</code> in secrets for live AI.</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

        # Navigation state sync so buttons inside pages can jump cleanly
        current_page = st.session_state.get("nav_page", "Home Dashboard")
        if current_page not in PAGES:
            current_page = "Home Dashboard"

        selected = st.radio(
            "Navigation",
            PAGES,
            index=PAGES.index(current_page),
            label_visibility="collapsed",
        )
        st.session_state["nav_page"] = selected

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Evaluations", total_evaluations)
        with col2:
            st.metric("Avg Score", f"{avg_score:.1f}" if total_evaluations else "—")

        st.divider()
        st.caption(
            "Scoring Rubric: Mistake ID (25%) · Localization (25%) · "
            "Explanation (20%) · Guidance (20%) · Feedback (10%)"
        )

    return selected

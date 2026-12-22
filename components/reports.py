"""Reusable evaluation report and side-by-side comparison renderers."""

from __future__ import annotations

import json
from typing import Dict

import plotly.graph_objects as go
import streamlit as st

from components.dashboard import make_criteria_radar_chart, make_score_gauge
from scoring import CRITERIA_CONFIG


def render_evaluation_report(record: Dict[str, object]) -> None:
    """Render a full, structured pedagogical evaluation report."""
    score = float(record["weighted_score"])
    raw_score = float(record.get("raw_weighted_score", score))
    grade_label = str(record["grade_label"])
    grade_color = str(record["grade_color"])
    criteria = record["criteria"]  # type: ignore[index]

    # Top metadata pills
    student_badge = (
        '<span class="ee-badge ee-badge-live">Student Answer: Correct</span>'
        if record.get("student_answer_correct")
        else '<span class="ee-badge ee-badge-demo">Student Answer: Incorrect</span>'
    )
    tutor_badge = (
        '<span class="ee-badge ee-badge-live">Tutor Content: Accurate</span>'
        if record.get("tutor_answer_correct")
        else '<span class="ee-badge ee-badge-danger">Tutor Content: Inaccurate / Misleading</span>'
    )
    mode_badge = f'<span class="ee-badge ee-badge-cyan">{record.get("evaluation_mode", "Evaluation")}</span>'

    st.markdown(
        f"{student_badge}{tutor_badge}{mode_badge}"
        f'<span class="ee-badge ee-badge-accent">{record.get("subject", "")} · {record.get("difficulty", "")}</span>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Top row: Gauge + Summary + Radar
    col_gauge, col_summary, col_radar = st.columns([1.05, 1.35, 1.25])
    with col_gauge:
        st.plotly_chart(
            make_score_gauge(score, grade_label, grade_color),
            use_container_width=True,
            key=f"gauge_{record.get('id', 'active')}",
        )
        if abs(raw_score - score) > 0.05:
            st.caption(f"Raw weighted score: {raw_score:.1f}/100 (capped at {score:.1f} by factual accuracy safeguard).")
        else:
            st.caption(f"Reference Answer: **{record.get('reference_answer', 'N/A')}**")

    with col_summary:
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">Pedagogical Verdict</div>
                <p style="color:#E2E8F0;font-size:0.93rem;line-height:1.5;margin-bottom:0.65rem;">
                    {record.get("overall_summary", "")}
                </p>
                <div style="font-size:0.84rem;color:#94A3B8;">
                    <strong style="color:#CBD5E1;">Detected Student Misconception:</strong><br/>
                    {record.get("detected_misconception", "None identified.")}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.download_button(
            label="Export Evaluation JSON",
            data=json.dumps(record, indent=2),
            file_name=f"edueval_report_{record.get('id', 'session')}.json",
            mime="application/json",
            use_container_width=True,
        )

    with col_radar:
        series_label = str(record.get("tutor_label", "AI Tutor"))
        vals = {k: float(criteria[k]["score"]) for k in CRITERIA_CONFIG}
        st.plotly_chart(
            make_criteria_radar_chart({series_label: vals}, title="5-Criteria Rubric Profile"),
            use_container_width=True,
            key=f"radar_{record.get('id', 'active')}",
        )

    # Safeguard Alerts
    flags = record.get("safeguard_flags", [])
    if flags:
        st.subheader("Pedagogical Safeguard Checks")
        for flag in flags:
            sev = str(flag.get("severity", "info"))
            msg = f"**{flag.get('code', 'SAFEGUARD')}**: {flag.get('message', '')}"
            if sev == "critical":
                st.error(msg)
            elif sev == "warning":
                st.warning(msg)
            else:
                st.info(msg)

    # Conversation context card
    st.subheader("Evaluated Tutoring Interaction")
    ctx_a, ctx_b = st.columns([1, 1.4])
    with ctx_a:
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">Student Input</div>
                <div class="ee-muted">Question</div>
                <div style="color:#F8FAFC;font-weight:600;margin-bottom:0.6rem;">{record.get("question", "")}</div>
                <div class="ee-muted">Student's Attempted Answer</div>
                <div style="color:#FBBF24;font-weight:700;margin-bottom:0.6rem;">{record.get("student_answer", "")}</div>
                <div class="ee-muted">Verified Reference Answer</div>
                <div style="color:#34D399;font-weight:700;">{record.get("reference_answer", "")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ctx_b:
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">AI Tutor Response ({record.get("tutor_label", "AI Tutor")})</div>
                <div style="color:#E2E8F0;font-size:0.93rem;line-height:1.55;white-space:pre-wrap;">{record.get("tutor_response", "")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Detailed 5-Criteria Breakdown
    st.subheader("Detailed Pedagogical Criteria Breakdown")
    for key, meta in CRITERIA_CONFIG.items():
        crit = criteria[key]
        c_score = float(crit["score"])
        weight_pct = int(meta["weight_pct"])
        contribution = round(c_score * float(meta["weight"]), 1)
        bar_color = str(meta["color"])

        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:0.35rem;">
                <span style="font-weight:700;color:#F1F5F9;font-size:0.96rem;">
                    {meta["label"]} <span class="ee-muted">({weight_pct}% weight)</span>
                </span>
                <span style="font-weight:800;color:{bar_color};font-size:0.98rem;">
                    {c_score:.1f}/100 <span class="ee-muted" style="font-weight:500;">(+{contribution:.1f} pts)</span>
                </span>
            </div>
            <div class="ee-bar-track">
                <div class="ee-bar-fill" style="width:{c_score:.1f}%;background:{bar_color};"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander(f"Inspect {meta['label']} — Reasoning, Evidence & Suggestions", expanded=(c_score < 50)):
            st.markdown(f"**Reasoning:** {crit.get('reasoning', '')}")
            st.markdown(
                f'<div class="ee-muted" style="font-size:0.8rem;margin-top:0.35rem;">Evidence from Tutor Response:</div>'
                f'<div class="ee-quote">“{crit.get("evidence", "")}”</div>',
                unsafe_allow_html=True,
            )
            w_col, s_col = st.columns(2)
            with w_col:
                st.markdown("**Identified Weaknesses**")
                weaknesses = crit.get("weaknesses", [])
                if weaknesses:
                    for w in weaknesses:
                        st.markdown(f"- {w}")
                else:
                    st.caption("No significant weaknesses flagged.")
            with s_col:
                st.markdown("**Improvement Suggestions**")
                suggestions = crit.get("improvement_suggestions", [])
                if suggestions:
                    for s in suggestions:
                        st.markdown(f"- {s}")
                else:
                    st.caption("Maintain current standard.")

    # Strengths, Teaching Mistakes & Recommendations
    st.subheader("Synthesis & Action Plan")
    syn1, syn2, syn3 = st.columns(3)
    with syn1:
        st.markdown('<div class="ee-card-title" style="color:#34D399;">Strengths</div>', unsafe_allow_html=True)
        for item in record.get("strengths", []):
            st.markdown(f"- {item}")
        if not record.get("strengths"):
            st.caption("None highlighted.")
    with syn2:
        st.markdown('<div class="ee-card-title" style="color:#F87171;">Detected Teaching Mistakes</div>', unsafe_allow_html=True)
        for item in record.get("teaching_mistakes", []):
            st.markdown(f"- {item}")
        if not record.get("teaching_mistakes"):
            st.caption("No teaching mistakes detected.")
    with syn3:
        st.markdown('<div class="ee-card-title" style="color:#67E8F9;">Top Recommendations</div>', unsafe_allow_html=True)
        for item in record.get("top_recommendations", []):
            st.markdown(f"- {item}")
        if not record.get("top_recommendations"):
            st.caption("No critical changes needed.")


def render_comparison_chart(record_a: Dict[str, object], record_b: Dict[str, object]) -> None:
    """Side-by-side grouped bar chart comparing two tutor evaluations."""
    labels = [str(meta["label"]) for meta in CRITERIA_CONFIG.values()]
    scores_a = [float(record_a["criteria"][k]["score"]) for k in CRITERIA_CONFIG]  # type: ignore[index]
    scores_b = [float(record_b["criteria"][k]["score"]) for k in CRITERIA_CONFIG]  # type: ignore[index]

    name_a = f"#{record_a.get('id', 'A')} {record_a.get('tutor_label', 'Tutor A')} ({record_a['weighted_score']:.1f})"
    name_b = f"#{record_b.get('id', 'B')} {record_b.get('tutor_label', 'Tutor B')} ({record_b['weighted_score']:.1f})"

    fig = go.Figure()
    fig.add_trace(go.Bar(name=name_a, x=labels, y=scores_a, marker_color="#10B981", text=[f"{s:.0f}" for s in scores_a], textposition="outside"))
    fig.add_trace(go.Bar(name=name_b, x=labels, y=scores_b, marker_color="#EF4444", text=[f"{s:.0f}" for s in scores_b], textposition="outside"))
    fig.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(19,28,49,0.55)",
        font=dict(color="#E2E8F0"),
        title=dict(text="Side-by-Side Pedagogical Comparison", font=dict(size=15, color="#F8FAFC")),
        yaxis=dict(range=[0, 114], gridcolor="rgba(148,163,184,0.12)", title="Score (0–100)"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5),
        margin=dict(l=28, r=24, t=42, b=36),
        height=370,
    )
    st.plotly_chart(fig, use_container_width=True)

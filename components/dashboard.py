"""Interactive Plotly visualizations and dashboard widgets for EduEval AI."""

from __future__ import annotations

from typing import Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from scoring import CRITERIA_CONFIG

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(19,28,49,0.55)",
    font=dict(color="#E2E8F0", family="sans-serif"),
    margin=dict(l=28, r=24, t=42, b=32),
)


def make_criteria_bar_chart(criteria_avgs: Dict[str, float], title: str = "Average Score by Pedagogical Criterion") -> go.Figure:
    """Horizontal bar chart showing average score per criterion with weights."""
    rows = []
    for key, meta in CRITERIA_CONFIG.items():
        rows.append(
            {
                "Criterion": f"{meta['label']} ({meta['weight_pct']}%)",
                "Score": float(criteria_avgs.get(key, 0.0)),
                "Color": str(meta["color"]),
            }
        )
    df = pd.DataFrame(rows)
    fig = go.Figure(
        go.Bar(
            x=df["Score"],
            y=df["Criterion"],
            orientation="h",
            marker=dict(color=df["Color"], line=dict(width=0)),
            text=[f"{v:.1f}" for v in df["Score"]],
            textposition="outside",
            hovertemplate="%{y}: <b>%{x:.1f}/100</b><extra></extra>",
        )
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text=title, font=dict(size=15, color="#F8FAFC")),
        xaxis=dict(range=[0, 112], gridcolor="rgba(148,163,184,0.12)", title="Score (0–100)"),
        yaxis=dict(autorange="reversed", title=""),
        height=320,
    )
    return fig


def make_criteria_radar_chart(
    series: Dict[str, Dict[str, float]],
    title: str = "Pedagogical Profile Comparison",
) -> go.Figure:
    """Radar chart comparing one or more evaluation records across the 5 criteria."""
    categories = [str(meta["label"]) for meta in CRITERIA_CONFIG.values()]
    palette = ["#6366F1", "#22D3EE", "#10B981", "#F59E0B", "#EC4899"]

    fig = go.Figure()
    for idx, (label, values_map) in enumerate(series.items()):
        r_vals = [float(values_map.get(k, 0.0)) for k in CRITERIA_CONFIG]
        r_vals.append(r_vals[0])
        theta_vals = categories + [categories[0]]
        color = palette[idx % len(palette)]
        fig.add_trace(
            go.Scatterpolar(
                r=r_vals,
                theta=theta_vals,
                fill="toself",
                name=label,
                line=dict(color=color, width=2.4),
                opacity=0.85,
            )
        )

    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text=title, font=dict(size=15, color="#F8FAFC")),
        polar=dict(
            bgcolor="rgba(19,28,49,0.55)",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="rgba(148,163,184,0.18)",
                tickfont=dict(size=10, color="#94A3B8"),
            ),
            angularaxis=dict(
                gridcolor="rgba(148,163,184,0.18)",
                tickfont=dict(size=11, color="#E2E8F0"),
            ),
        ),
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        height=370,
    )
    return fig


def make_score_trend_chart(records: List[Dict[str, object]]) -> go.Figure:
    """Line chart tracking weighted pedagogical scores over evaluation sessions."""
    ordered = sorted(records, key=lambda r: (str(r.get("created_at", "")), int(r.get("id", 0))))
    df = pd.DataFrame(
        [
            {
                "Session": f"#{r.get('id', i+1)} · {str(r.get('tutor_label', 'Tutor'))[:18]}",
                "Timestamp": str(r.get("created_at", "")),
                "Score": float(r["weighted_score"]),
                "Grade": str(r.get("grade_label", "")),
                "Question": str(r.get("question", ""))[:42],
            }
            for i, r in enumerate(ordered)
        ]
    )
    fig = go.Figure(
        go.Scatter(
            x=df["Session"],
            y=df["Score"],
            mode="lines+markers",
            line=dict(color="#22D3EE", width=3),
            marker=dict(
                size=10,
                color=df["Score"],
                colorscale="Viridis",
                cmin=0,
                cmax=100,
                line=dict(color="#0B1120", width=1.5),
            ),
            customdata=df[["Grade", "Question", "Timestamp"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Weighted Score: <b>%{y:.1f}/100</b><br>"
                "Grade: %{customdata[0]}<br>"
                "Question: %{customdata[1]}<br>"
                "Time: %{customdata[2]}<extra></extra>"
            ),
        )
    )
    fig.add_hline(
        y=75,
        line_dash="dash",
        line_color="rgba(16,185,129,0.55)",
        annotation_text="Proficient (75)",
        annotation_position="top left",
        annotation_font=dict(color="#34D399", size=11),
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Pedagogical Score Trend Across Sessions", font=dict(size=15, color="#F8FAFC")),
        yaxis=dict(range=[0, 105], gridcolor="rgba(148,163,184,0.12)", title="Weighted Score"),
        xaxis=dict(gridcolor="rgba(148,163,184,0.08)", tickangle=-20),
        height=330,
    )
    return fig


def make_mistakes_bar_chart(mistake_counts: Dict[str, int]) -> go.Figure:
    """Bar chart of most frequently detected teaching mistakes."""
    if not mistake_counts:
        fig = go.Figure()
        fig.update_layout(**PLOT_LAYOUT, title="Frequently Detected Teaching Mistakes", height=280)
        return fig

    sorted_items = sorted(mistake_counts.items(), key=lambda x: x[1], reverse=True)[:8]
    labels = [item[0][:55] + ("…" if len(item[0]) > 55 else "") for item in sorted_items]
    counts = [item[1] for item in sorted_items]

    fig = go.Figure(
        go.Bar(
            x=counts,
            y=labels,
            orientation="h",
            marker=dict(color="#F97316"),
            text=counts,
            textposition="outside",
            hovertemplate="%{y}<br>Occurrences: <b>%{x}</b><extra></extra>",
        )
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Frequently Detected Teaching Mistakes", font=dict(size=15, color="#F8FAFC")),
        xaxis=dict(title="Frequency", gridcolor="rgba(148,163,184,0.12)", dtick=1),
        yaxis=dict(autorange="reversed", title=""),
        height=320,
    )
    return fig


def make_subject_breakdown_chart(records: List[Dict[str, object]]) -> go.Figure:
    """Grouped bar chart of average weighted score by subject."""
    df = pd.DataFrame(
        [
            {
                "Subject": str(r["subject"]),
                "Score": float(r["weighted_score"]),
            }
            for r in records
        ]
    )
    grouped = df.groupby("Subject", as_index=False)["Score"].mean().sort_values("Score", ascending=False)
    fig = px.bar(
        grouped,
        x="Subject",
        y="Score",
        color="Score",
        color_continuous_scale=["#EF4444", "#F59E0B", "#22D3EE", "#10B981"],
        range_color=[0, 100],
        text_auto=".1f",
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Average Pedagogical Score by Subject", font=dict(size=15, color="#F8FAFC")),
        yaxis=dict(range=[0, 108], gridcolor="rgba(148,163,184,0.12)"),
        xaxis=dict(title=""),
        coloraxis_showscale=False,
        height=320,
    )
    return fig


def make_score_gauge(score: float, grade_label: str, color: str) -> go.Figure:
    """Plotly radial gauge for an individual evaluation report."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number=dict(suffix="/100", font=dict(size=34, color="#F8FAFC")),
            title=dict(text=f"Overall Score · {grade_label}", font=dict(size=15, color="#CBD5E1")),
            gauge=dict(
                axis=dict(range=[0, 100], tickcolor="#94A3B8"),
                bar=dict(color=color),
                bgcolor="rgba(15,23,42,0.7)",
                borderwidth=1,
                bordercolor="rgba(148,163,184,0.25)",
                steps=[
                    dict(range=[0, 40], color="rgba(239,68,68,0.18)"),
                    dict(range=[40, 60], color="rgba(249,115,22,0.18)"),
                    dict(range=[60, 75], color="rgba(245,158,11,0.18)"),
                    dict(range=[75, 88], color="rgba(34,211,238,0.18)"),
                    dict(range=[88, 100], color="rgba(16,185,129,0.22)"),
                ],
            ),
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E2E8F0"),
        margin=dict(l=18, r=18, t=38, b=10),
        height=245,
    )
    return fig

"""EduEval AI – Intelligent Evaluation Platform for AI Tutors.

Main Streamlit application integrating:
1. Home Dashboard
2. AI Tutor
3. Evaluate Tutor
4. Evaluation Report
5. Analytics
6. Evaluation History
7. About Project
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from components.dashboard import (
    make_criteria_bar_chart,
    make_criteria_radar_chart,
    make_mistakes_bar_chart,
    make_score_trend_chart,
    make_subject_breakdown_chart,
)
from components.reports import render_comparison_chart, render_evaluation_report
from components.sidebar import render_sidebar
from components.styles import inject_styles, render_hero, render_kpi_card
from database import (
    delete_evaluation,
    get_all_evaluations,
    get_analytics_summary,
    get_evaluation_by_id,
    init_db,
    reset_demo_data,
    save_evaluation,
    seed_demo_data,
)
from demo_data import DEMO_SCENARIOS, get_scenario_by_id
from evaluator import evaluate_tutor_response
from gemini_client import get_api_status
from scoring import CRITERIA_CONFIG
from tutor import generate_tutor_response

st.set_page_config(
    page_title="EduEval AI – AI Tutor Evaluation Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

SUBJECTS = ["Mathematics", "Physics", "Computer Science", "Chemistry", "Biology", "English", "History"]
DIFFICULTIES = ["Elementary", "Middle School", "High School", "University"]


def navigate_to(page: str) -> None:
    st.session_state["nav_page"] = page
    st.rerun()


def bootstrap() -> None:
    """Initialize CSS, SQLite DB, seed synthetic demos once, and default session state."""
    inject_styles()
    init_db()
    seed_demo_data()

    if "active_report" not in st.session_state:
        all_rows = get_all_evaluations(limit=1)
        st.session_state["active_report"] = all_rows[0] if all_rows else None
    if "tutor_draft" not in st.session_state:
        st.session_state["tutor_draft"] = None


# ---------------------------------------------------------------------------
# Page 1: Home Dashboard
# ---------------------------------------------------------------------------
def page_home(records: list, summary: dict) -> None:
    render_hero(
        "EduEval AI – Intelligent Evaluation Platform for AI Tutors",
        "Evaluate the pedagogical quality of AI tutoring systems—measuring mistake identification, "
        "error localization, explanation clarity, scaffolding, and actionable feedback instead of "
        "merely checking answer correctness.",
        badge_text="Pedagogical Intelligence Engine",
    )

    # Top KPI row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Overall Pedagogical Score",
            f"{summary['avg_score']:.1f}/100" if summary["total"] else "—",
            f"Across {summary['total']} evaluated session(s)",
            "#22D3EE",
        )
    with k2:
        render_kpi_card(
            "Highest / Lowest",
            f"{summary['best_score']:.0f} / {summary['lowest_score']:.0f}" if summary["total"] else "—",
            "Quality spread across tutors",
            "#10B981",
        )
    with k3:
        render_kpi_card(
            "Tutor Content Accuracy",
            f"{summary['tutor_accuracy_pct']:.0f}%" if summary["total"] else "—",
            "Responses without factual errors",
            "#A5B4FC",
        )
    with k4:
        render_kpi_card(
            "Safeguard Alerts Triggered",
            str(summary["safeguard_alerts"]),
            "Errors, answer dumps & evidence checks",
            "#FBBF24",
        )

    st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)

    # Quick launch demo actions
    st.subheader("Live Hackathon Demo Launchpad")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown(
            """
            <div class="ee-card">
                <span class="ee-badge ee-badge-live">Exemplary Teaching</span>
                <div class="ee-card-title" style="margin-top:0.45rem;">Demo 1: 5 × 4 (Strong Tutor)</div>
                <p class="ee-muted">Student answers 25. Tutor diagnoses 5×5 confusion, teaches repeated addition, and scaffolds the final step.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Strong Tutor Report", use_container_width=True, type="primary"):
            s = get_scenario_by_id("demo_5x4_strong")
            if s:
                res = evaluate_tutor_response(
                    question=str(s["question"]),
                    student_answer=str(s["student_answer"]),
                    tutor_response=str(s["tutor_response"]),
                    subject=str(s["subject"]),
                    difficulty=str(s["difficulty"]),
                    tutor_label=str(s["tutor_label"]),
                    force_demo=True,
                )
                if res["ok"]:
                    st.session_state["active_report"] = res["result"]
                    navigate_to("Evaluation Report")

    with d2:
        st.markdown(
            """
            <div class="ee-card">
                <span class="ee-badge ee-badge-danger">Poor Teaching Detected</span>
                <div class="ee-card-title" style="margin-top:0.45rem;">Demo 2: 5 × 4 (Poor Tutor)</div>
                <p class="ee-muted">Tutor gives a wrong answer (9), confuses × with +, ignores the misconception, and uses discouraging phrasing.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Inspect Poor Tutor Detection", use_container_width=True):
            s = get_scenario_by_id("demo_5x4_poor")
            if s:
                res = evaluate_tutor_response(
                    question=str(s["question"]),
                    student_answer=str(s["student_answer"]),
                    tutor_response=str(s["tutor_response"]),
                    subject=str(s["subject"]),
                    difficulty=str(s["difficulty"]),
                    tutor_label=str(s["tutor_label"]),
                    force_demo=True,
                )
                if res["ok"]:
                    st.session_state["active_report"] = res["result"]
                    navigate_to("Evaluation Report")

    with d3:
        st.markdown(
            """
            <div class="ee-card">
                <span class="ee-badge ee-badge-accent">Custom Workflow</span>
                <div class="ee-card-title" style="margin-top:0.45rem;">Generate & Evaluate Live</div>
                <p class="ee-muted">Run the independent AI Tutor on a student mistake, then send its response directly to the AI Evaluation Engine.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Launch AI Tutor Module", use_container_width=True):
            navigate_to("AI Tutor")

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    # Charts row
    if records:
        c1, c2 = st.columns([1.2, 1])
        with c1:
            st.plotly_chart(make_score_trend_chart(records), width="stretch")
        with c2:
            st.plotly_chart(make_criteria_bar_chart(summary["criteria_avgs"]), width="stretch")

    # Workflow visual strip
    st.subheader("System Workflow Architecture")
    steps = [
        ("01", "Question + Student Answer"),
        ("02", "AI Tutor Generates Guidance"),
        ("03", "Independent AI Evaluator"),
        ("04", "5-Criteria Semantic Rubric"),
        ("05", "Weighted Scoring & Safeguards"),
        ("06", "Report & Analytics Dashboard"),
    ]
    cols = st.columns(len(steps))
    for col, (num, label) in zip(cols, steps):
        with col:
            st.markdown(
                f'<div class="ee-flow-step"><div class="ee-flow-num">{num}</div><div>{label}</div></div>',
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Page 2: AI Tutor
# ---------------------------------------------------------------------------
def page_ai_tutor() -> None:
    render_hero(
        "AI Tutor Workspace",
        "Test how the pedagogical AI Tutor responds to a student's question and attempted answer. "
        "It prioritizes hints, concept clarity, and scaffolding—not just dumping the final answer.",
        badge_text="Module 1 · Independent Tutor",
    )

    api_status = get_api_status()
    preset_col, _ = st.columns([1.4, 1])
    with preset_col:
        preset = st.selectbox(
            "Load a Quick Example (Optional)",
            ["Custom Input", "5 × 4 (Student answers 25)", "2x + 6 = 14 (Student answers x = 10)", "F = ma (Student answers 7 N)"],
        )

    default_q, default_a, default_subj, default_diff = "", "", "Mathematics", "Elementary"
    if preset == "5 × 4 (Student answers 25)":
        default_q, default_a, default_subj, default_diff = "What is 5 × 4?", "25", "Mathematics", "Elementary"
    elif preset == "2x + 6 = 14 (Student answers x = 10)":
        default_q, default_a, default_subj, default_diff = "Solve for x: 2x + 6 = 14", "x = 10", "Mathematics", "Middle School"
    elif preset == "F = ma (Student answers 7 N)":
        default_q, default_a, default_subj, default_diff = (
            "A 3 kg object accelerates at 4 m/s². What is the net force acting on it?",
            "7 N",
            "Physics",
            "High School",
        )

    with st.form("tutor_form"):
        col_q, col_meta = st.columns([1.8, 1])
        with col_q:
            question = st.text_area("Student Question", value=default_q, placeholder="e.g., What is 5 × 4?", height=95)
            student_answer = st.text_input("Student's Attempted Answer", value=default_a, placeholder="e.g., 25")
        with col_meta:
            subject = st.selectbox("Subject", SUBJECTS, index=SUBJECTS.index(default_subj))
            difficulty = st.selectbox("Difficulty Level", DIFFICULTIES, index=DIFFICULTIES.index(default_diff))
            force_demo = st.checkbox(
                "Use Demo Mode",
                value=not api_status["ready"],
                help="Uses built-in synthetic responses when Gemini API is unavailable or disabled.",
            )

        submitted = st.form_submit_button("Generate Tutoring Response", type="primary", use_container_width=True)

    if submitted:
        with st.spinner("Generating pedagogical tutoring response..."):
            res = generate_tutor_response(
                question=question,
                student_answer=student_answer,
                subject=subject,
                difficulty=difficulty,
                force_demo=force_demo,
            )
        if not res["ok"]:
            st.error(res["error"])
        else:
            st.session_state["tutor_draft"] = {
                "question": question.strip(),
                "student_answer": student_answer.strip(),
                "subject": subject,
                "difficulty": difficulty,
                "tutor_response": res["tutor_response"],
                "tutor_label": res["tutor_label"],
                "mode": res["mode"],
                "notice": res.get("notice"),
            }

    draft = st.session_state.get("tutor_draft")
    if draft:
        if draft.get("notice"):
            st.info(draft["notice"])

        st.markdown(
            f"""
            <div class="ee-card">
                <span class="ee-badge ee-badge-cyan">{html.escape(str(draft["mode"]))}</span>
                <span class="ee-badge ee-badge-accent">{html.escape(str(draft["subject"]))} · {html.escape(str(draft["difficulty"]))}</span>
                <div class="ee-card-title" style="margin-top:0.65rem;">Generated Tutoring Response ({html.escape(str(draft["tutor_label"]))})</div>
                <div style="color:#E2E8F0;font-size:0.97rem;line-height:1.65;white-space:pre-wrap;">{html.escape(str(draft["tutor_response"]))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        btn_a, btn_b = st.columns([1.2, 2])
        with btn_a:
            if st.button("Send to AI Evaluation Engine →", type="primary", use_container_width=True):
                st.session_state["eval_prefill"] = dict(draft)
                navigate_to("Evaluate Tutor")
        with btn_b:
            st.caption("The Evaluation Engine is logically independent—it scores the tutor above with a separate rubric and prompt.")


# ---------------------------------------------------------------------------
# Page 3: Evaluate Tutor
# ---------------------------------------------------------------------------
def page_evaluate_tutor() -> None:
    render_hero(
        "Independent AI Evaluation Engine",
        "Submit any student question, student answer, and AI tutor response to assess teaching "
        "quality across five weighted pedagogical criteria with evidence-backed reasoning.",
        badge_text="Module 2 · Semantic Rubric Evaluator",
    )

    api_status = get_api_status()

    # Built-in scenario loader
    scenario_options = {s["title"]: s["id"] for s in DEMO_SCENARIOS}
    picker_labels = ["Custom / From AI Tutor"] + list(scenario_options.keys())
    selected_label = st.selectbox("Load a Built-In Evaluation Scenario", picker_labels)

    prefill = st.session_state.get("eval_prefill")
    if selected_label != "Custom / From AI Tutor":
        sc = get_scenario_by_id(scenario_options[selected_label])
        q_val = str(sc["question"])
        a_val = str(sc["student_answer"])
        t_val = str(sc["tutor_response"])
        subj_val = str(sc["subject"])
        diff_val = str(sc["difficulty"])
        lbl_val = str(sc["tutor_label"])
    elif prefill:
        q_val = str(prefill.get("question", ""))
        a_val = str(prefill.get("student_answer", ""))
        t_val = str(prefill.get("tutor_response", ""))
        subj_val = str(prefill.get("subject", "Mathematics"))
        diff_val = str(prefill.get("difficulty", "Elementary"))
        lbl_val = str(prefill.get("tutor_label", "AI Tutor"))
    else:
        q_val, a_val, t_val, subj_val, diff_val, lbl_val = (
            "What is 5 × 4?",
            "25",
            str(DEMO_SCENARIOS[0]["tutor_response"]),
            "Mathematics",
            "Elementary",
            "EduTutor v2 (Scaffolded)",
        )

    with st.form("evaluate_form"):
        c1, c2 = st.columns([1.4, 1])
        with c1:
            question = st.text_area("Student Question", value=q_val, height=85)
            tutor_response = st.text_area(
                "AI Tutor Response to Evaluate",
                value=t_val,
                height=175,
                help="Paste any response from ChatGPT, Gemini, a custom bot, or our AI Tutor module.",
            )
        with c2:
            student_answer = st.text_input("Student Attempted Answer", value=a_val)
            tutor_label = st.text_input("Tutor System Name / Label", value=lbl_val)
            subject = st.selectbox("Subject", SUBJECTS, index=SUBJECTS.index(subj_val) if subj_val in SUBJECTS else 0)
            difficulty = st.selectbox("Difficulty Level", DIFFICULTIES, index=DIFFICULTIES.index(diff_val) if diff_val in DIFFICULTIES else 0)
            force_demo = st.checkbox(
                "Use Demo Mode (Built-in Benchmarks)",
                value=not api_status["ready"],
                help="Uncheck when GEMINI_API_KEY is configured to run live semantic Gemini evaluation.",
            )

        save_to_db = st.checkbox("Save evaluation result to SQLite History", value=True)
        run_eval = st.form_submit_button("Run Pedagogical Evaluation", type="primary", use_container_width=True)

    if run_eval:
        with st.spinner("Running independent pedagogical evaluation & safeguard checks..."):
            res = evaluate_tutor_response(
                question=question,
                student_answer=student_answer,
                tutor_response=tutor_response,
                subject=subject,
                difficulty=difficulty,
                tutor_label=tutor_label.strip() or "AI Tutor",
                force_demo=force_demo,
            )

        if not res["ok"]:
            st.error(res["error"])
        else:
            record = res["result"]
            if res.get("notice"):
                st.info(res["notice"])
            if save_to_db:
                row_id = save_evaluation(record)
                record["id"] = row_id
                st.success(f"Evaluation completed & saved to history (Session #{row_id}). Weighted Score: **{record['weighted_score']:.1f}/100 ({record['grade_label']})**.")
            else:
                st.success(f"Evaluation completed. Weighted Score: **{record['weighted_score']:.1f}/100 ({record['grade_label']})**.")
            st.session_state["active_report"] = record
            st.session_state["last_eval_report"] = record
            st.session_state["last_eval_notice"] = res.get("notice")
            st.session_state["eval_prefill"] = None

    last_eval = st.session_state.get("last_eval_report")
    if last_eval:
        if st.session_state.get("last_eval_notice") and not run_eval:
            st.info(st.session_state["last_eval_notice"])

        nav_col, clear_col = st.columns([1.4, 2.6])
        with nav_col:
            if st.button("Open Full Evaluation Report →", type="secondary", use_container_width=True):
                st.session_state["active_report"] = last_eval
                navigate_to("Evaluation Report")
        with clear_col:
            if st.button("Clear Preview"):
                st.session_state["last_eval_report"] = None
                st.session_state["last_eval_notice"] = None
                st.rerun()

        st.divider()
        render_evaluation_report(last_eval, key_prefix="eval_preview")


# ---------------------------------------------------------------------------
# Page 4: Evaluation Report
# ---------------------------------------------------------------------------
def page_evaluation_report(records: list) -> None:
    render_hero(
        "Detailed Evaluation Report",
        "Inspect the weighted score breakdown, direct evidence quotes, safeguard flags, "
        "detected teaching mistakes, and actionable improvement recommendations.",
        badge_text="Evidence-Backed Report",
    )

    active = st.session_state.get("active_report")
    if records:
        options = {
            f"#{r['id']} · {r['tutor_label']} — {r['question'][:42]} ({r['weighted_score']:.1f}/100)": r["id"]
            for r in records
        }
        labels = list(options.keys())
        default_idx = 0
        if active and active.get("id") in options.values():
            for i, lbl in enumerate(labels):
                if options[lbl] == active.get("id"):
                    default_idx = i
                    break

        chosen = st.selectbox("Select Saved Evaluation Report", labels, index=default_idx)
        chosen_record = get_evaluation_by_id(options[chosen])
        if chosen_record:
            active = chosen_record
            st.session_state["active_report"] = active

    if not active:
        st.warning("No evaluation report available yet. Run an evaluation in **Evaluate Tutor** first.")
        return

    render_evaluation_report(active)


# ---------------------------------------------------------------------------
# Page 5: Analytics
# ---------------------------------------------------------------------------
def page_analytics(records: list, summary: dict) -> None:
    render_hero(
        "Pedagogical Analytics Dashboard",
        "Track AI tutor quality trends, pinpoint recurring teaching mistakes, compare performance "
        "across subjects, and identify the highest-leverage improvements.",
        badge_text="Module 3 · Insights & Trends",
    )

    if not records:
        st.info("No evaluation records found. Run an evaluation or load demo data from Evaluation History.")
        return

    # Filter bar
    f1, f2 = st.columns(2)
    subjects_present = sorted({str(r["subject"]) for r in records})
    with f1:
        subj_filter = st.multiselect("Filter by Subject", subjects_present, default=subjects_present)
    with f2:
        tutors_present = sorted({str(r["tutor_label"]) for r in records})
        tutor_filter = st.multiselect("Filter by AI Tutor", tutors_present, default=tutors_present)

    filtered = [
        r
        for r in records
        if str(r["subject"]) in subj_filter and str(r["tutor_label"]) in tutor_filter
    ]
    if not filtered:
        st.warning("No evaluations match the selected filters.")
        return

    f_summary = get_analytics_summary(filtered)

    # KPI row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_kpi_card("Filtered Avg Score", f"{f_summary['avg_score']:.1f}/100", f"{f_summary['total']} session(s)", "#22D3EE")
    with m2:
        weakest_key = min(f_summary["criteria_avgs"], key=f_summary["criteria_avgs"].get)
        render_kpi_card(
            "Weakest Criterion",
            f"{f_summary['criteria_avgs'][weakest_key]:.1f}",
            str(CRITERIA_CONFIG[weakest_key]["label"]),
            "#F97316",
        )
    with m3:
        strongest_key = max(f_summary["criteria_avgs"], key=f_summary["criteria_avgs"].get)
        render_kpi_card(
            "Strongest Criterion",
            f"{f_summary['criteria_avgs'][strongest_key]:.1f}",
            str(CRITERIA_CONFIG[strongest_key]["label"]),
            "#10B981",
        )
    with m4:
        render_kpi_card(
            "Detected Mistake Types",
            str(len(f_summary["mistake_counts"])),
            "Unique pedagogical issues logged",
            "#F59E0B",
        )

    st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(make_criteria_bar_chart(f_summary["criteria_avgs"]), width="stretch")
    with c2:
        st.plotly_chart(make_subject_breakdown_chart(filtered), width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(make_score_trend_chart(filtered), width="stretch")
    with c4:
        st.plotly_chart(make_mistakes_bar_chart(f_summary["mistake_counts"]), width="stretch")

    # Radar overview of top tutors
    st.subheader("Tutor Profile Comparison")
    tutor_profiles = {}
    for tutor_name in sorted({str(r["tutor_label"]) for r in filtered}):
        subset = [r for r in filtered if str(r["tutor_label"]) == tutor_name]
        sub_sum = get_analytics_summary(subset)
        tutor_profiles[tutor_name] = sub_sum["criteria_avgs"]
    st.plotly_chart(
        make_criteria_radar_chart(tutor_profiles, title="Average 5-Criteria Profile by AI Tutor"),
        width="stretch",
    )


# ---------------------------------------------------------------------------
# Page 6: Evaluation History
# ---------------------------------------------------------------------------
def page_history(records: list) -> None:
    render_hero(
        "Evaluation History & Comparison",
        "Browse persisted SQLite evaluations, inspect full reports, compare two tutor responses "
        "side by side, or reset the synthetic benchmark dataset.",
        badge_text="Module 4 · SQLite Persistence",
    )

    if records:
        table_df = pd.DataFrame(
            [
                {
                    "ID": r["id"],
                    "Timestamp": r["created_at"],
                    "Subject": r["subject"],
                    "Difficulty": r["difficulty"],
                    "Tutor": r["tutor_label"],
                    "Question": r["question"],
                    "Student Ans": r["student_answer"],
                    "Score": float(r["weighted_score"]),
                    "Grade": r["grade_label"],
                    "Tutor Accurate": "Yes" if r["tutor_answer_correct"] else "No",
                }
                for r in records
            ]
        )
        st.dataframe(
            table_df,
            width="stretch",
            hide_index=True,
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Weighted Score",
                    min_value=0,
                    max_value=100,
                    format="%.1f",
                ),
            },
        )

        # Actions bar
        id_options = {
            f"#{r['id']} · {r['tutor_label']} — {r['question'][:38]} ({r['weighted_score']:.1f})": r["id"]
            for r in records
        }
        col_sel, col_open, col_del = st.columns([2.2, 1, 0.8])
        with col_sel:
            selected_lbl = st.selectbox("Select an evaluation", list(id_options.keys()), label_visibility="collapsed")
            selected_id = id_options[selected_lbl]
        with col_open:
            if st.button("Open Detailed Report", type="primary", use_container_width=True):
                rec = get_evaluation_by_id(selected_id)
                if rec:
                    st.session_state["active_report"] = rec
                    navigate_to("Evaluation Report")
        with col_del:
            if st.button("Delete", use_container_width=True):
                delete_evaluation(selected_id)
                st.success(f"Deleted evaluation #{selected_id}.")
                st.rerun()

        # Side-by-side comparison
        if len(records) >= 2:
            st.divider()
            st.subheader("Compare Two Tutor Evaluations Side-by-Side")
            cmp_labels = list(id_options.keys())
            c_a, c_b = st.columns(2)
            with c_a:
                lbl_a = st.selectbox("Evaluation A", cmp_labels, index=0)
            with c_b:
                lbl_b = st.selectbox("Evaluation B", cmp_labels, index=min(1, len(cmp_labels) - 1))

            rec_a = get_evaluation_by_id(id_options[lbl_a])
            rec_b = get_evaluation_by_id(id_options[lbl_b])
            if rec_a and rec_b:
                render_comparison_chart(rec_a, rec_b)
                diff = float(rec_a["weighted_score"]) - float(rec_b["weighted_score"])
                st.caption(
                    f"Score gap: **{abs(diff):.1f} points** in favor of "
                    f"**{rec_a['tutor_label'] if diff >= 0 else rec_b['tutor_label']}**."
                )
    else:
        st.info("Your SQLite database is currently empty.")

    st.divider()
    if st.button("Reset & Reload Built-In Synthetic Demo Data"):
        count = reset_demo_data()
        st.success(f"Reloaded {count} synthetic demo evaluations.")
        st.rerun()


# ---------------------------------------------------------------------------
# Page 7: About Project
# ---------------------------------------------------------------------------
def page_about() -> None:
    render_hero(
        "About EduEval AI",
        "A hackathon-ready framework built to evaluate how effectively AI tutors actually teach—not "
        "just whether they output the right final answer.",
        badge_text="Architecture & Methodology",
    )

    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.markdown(
            """
            <div class="ee-card">
                <div class="ee-card-title">Why EduEval AI Matters</div>
                <p style="color:#CBD5E1;font-size:0.93rem;line-height:1.6;">
                    Most AI benchmarks only grade <strong>answer correctness</strong>. In real education,
                    giving a student the right answer without diagnosing their misconception is weak teaching—and
                    giving a wrong explanation with a confident tone can actively harm learning.
                </p>
                <p style="color:#CBD5E1;font-size:0.93rem;line-height:1.6;">
                    EduEval AI separates the <strong>AI Tutor</strong> from an independent
                    <strong>AI Evaluation Engine</strong>, enforces structured JSON output with Pydantic,
                    and applies deterministic pedagogical safeguards against unsupported scores, tutor hallucinations,
                    and score–critique mismatches.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="ee-card">
                <div class="ee-card-title">Technology Stack</div>
                <ul style="color:#CBD5E1;font-size:0.92rem;line-height:1.7;">
                    <li><strong>Frontend:</strong> Streamlit with custom dark EdTech SaaS theme</li>
                    <li><strong>AI Engine:</strong> Official Google Gen AI Python SDK (<code>google-genai</code>)</li>
                    <li><strong>Validation:</strong> Pydantic structured JSON schemas + deterministic safeguards</li>
                    <li><strong>Analytics & Data:</strong> Pandas & interactive Plotly charts</li>
                    <li><strong>Persistence:</strong> SQLite local evaluation database (<code>data/edueval.db</code>)</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        rubric_rows = "".join(
            f"""
            <div style="margin-bottom:0.75rem;">
                <div style="display:flex;justify-content:space-between;">
                    <strong style="color:{meta['color']};">{html.escape(str(meta['label']))}</strong>
                    <span style="color:#F8FAFC;font-weight:700;">{meta['weight_pct']}%</span>
                </div>
                <div class="ee-muted" style="font-size:0.83rem;">{html.escape(str(meta['description']))}</div>
            </div>
            """
            for meta in CRITERIA_CONFIG.values()
        )
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">Weighted Pedagogical Rubric</div>
                {rubric_rows}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Configuring Live Google Gemini Mode")
    st.code(
        """# .streamlit/secrets.toml (never commit this file to Git!)
GEMINI_API_KEY = "YOUR_ACTUAL_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-2.5-flash"
""",
        language="toml",
    )


def main() -> None:
    bootstrap()
    records = get_all_evaluations()
    summary = get_analytics_summary(records)
    selected_page = render_sidebar(summary["total"], summary["avg_score"])

    if selected_page == "Home Dashboard":
        page_home(records, summary)
    elif selected_page == "AI Tutor":
        page_ai_tutor()
    elif selected_page == "Evaluate Tutor":
        page_evaluate_tutor()
    elif selected_page == "Evaluation Report":
        page_evaluation_report(records)
    elif selected_page == "Analytics":
        page_analytics(records, summary)
    elif selected_page == "Evaluation History":
        page_history(records)
    elif selected_page == "About Project":
        page_about()


if __name__ == "__main__":
    main()

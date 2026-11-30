"""The new independent Scenario 2 investigation user interface."""
import csv
from datetime import datetime, timezone
import io
import json

import streamlit as st
from investigation_pdf import build_assessment_pdf
from new_investigation_engine import duration_text
from scenario2_engine import CASE, CHECKS, DIAGNOSES, build_report, get_check, utc_now
from attempt_store import record_event, save_report


def _initialize(student):
    if "s002_actions" not in st.session_state:
        st.session_state["s002_actions"] = []
        st.session_state["s002_started"] = utc_now()
        st.session_state["s002_completed"] = None
        st.session_state["s002_diagnosis"] = None
        st.session_state["s002_reasoning"] = ""
        record_event("S002",student,st.session_state["s002_started"],
                     st.session_state["s002_started"],"started")


def render_scenario2():
    student = st.session_state.get("locked_student_id", "")
    if not student:
        st.error("Return to the opening screen and enter your student ID.")
        return
    _initialize(student)
    from interface import banner
    banner('S002 · ATA 23 · Communications', 'Loss of VHF1 communication')
    st.caption("Training only. All observations are simulated. Use approved aircraft-specific documentation for real maintenance.")

    with st.sidebar:
        st.header("Scenario 2 session")
        st.caption("Nilai University student ID: **" + student + "** (locked for this attempt)")
        locked = bool(st.session_state.s002_actions) or st.session_state.s002_completed is not None
        mode = st.radio("Training mode", ["Guided Practice", "Independent Assessment"], key="s002_mode", disabled=locked,
                        help="Guided Practice explains test relevance as evidence is collected; Independent Assessment shows only simulated observations until the final report.")
        st.metric("Checks reviewed", len(st.session_state.s002_actions))
        st.caption("Elapsed time: " + duration_text(st.session_state.s002_started, st.session_state.s002_completed or utc_now()) + " (updates when you interact)")
        st.caption("Fixed hidden fault within this synthetic case. Each check can be selected once.")
        if st.button("Restart Scenario 2", use_container_width=True):
            if st.session_state.s002_completed is None:
                record_event("S002",student,st.session_state.s002_started,utc_now(),
                             "restarted_unfinished",{"checks":len(st.session_state.s002_actions)})
            for key in ("s002_actions", "s002_started", "s002_completed", "s002_diagnosis", "s002_reasoning", "s002_test"):
                st.session_state.pop(key, None)
            st.rerun()

    st.subheader("Pilot / maintenance defect report")
    st.info(CASE["report"])
    st.caption("Your task: collect evidence, distinguish plausible failed elements and submit a reasoned diagnosis. There are no live aircraft connections.")

    completed = st.session_state.s002_completed is not None
    actions = st.session_state.s002_actions
    workbench, evidence = st.columns([1, 1], gap='large') if not completed else (None, st.container())
    if not completed:
        with workbench:
            st.subheader("Diagnostic workbench")
            available = [c for c in CHECKS if c.id not in {a["test_id"] for a in actions}]
            if available:
                choices = {item.name: item.id for item in available}
                selected = st.selectbox("Choose the next simulated check", ["Select a diagnostic check..."] + list(choices),
                                        key="s002_test")
                if st.button("Run simulated check", type="primary"):
                    if selected == "Select a diagnostic check...":
                        st.warning("Choose a check first.")
                    else:
                        action = get_check(choices[selected])
                        entry = {
                            "timestamp_utc": utc_now(), "test_id": action.id, "label": action.name,
                            "result": action.observation, "interpretation": action.explanation,
                            "classification": action.classification, "evidence_points": action.evidence_points,
                        }
                        actions.append(entry)
                        record_event("S002",student,st.session_state.s002_started,entry["timestamp_utc"],
                                     "diagnostic_check",entry)
                        st.rerun()
            else:
                st.info("All available training checks have been reviewed. Submit your diagnosis below.")

    with evidence:
        if actions:
            st.subheader("Evidence collected")
            for number, row in enumerate(actions, 1):
                with st.expander(f"{number}. {row['label']}", expanded=(number == len(actions))):
                    st.write("**Simulated observation:** " + row["result"])
                    if mode == "Guided Practice" or completed:
                        st.caption("Learning interpretation: " + row["interpretation"])
            st.caption(f"{len(actions)} diagnostic check(s) reviewed. Checks and results are fictional training data.")

        elif not completed:
            st.subheader('Evidence collected')
            st.caption('Run a simulated check to see its observation here.')

    if not completed:
        st.subheader("Component / fault diagnosis")
        if len(actions) < 3:
            st.info("Review at least three diagnostic checks before submitting a diagnosis.")
        with st.form("s002_final_diagnosis"):
            diagnosis = st.radio("Which fault best explains the collected evidence?", DIAGNOSES, index=None)
            reasoning = st.text_area("Explain which observations support your choice (recorded, not automatically marked)",
                                      placeholder="I considered the radio, antenna and RF signal path because...", height=100)
            submit = st.form_submit_button("Submit final diagnosis", type="primary", disabled=len(actions) < 3)
        if submit:
            if diagnosis is None:
                st.warning("Choose a suspected failure before submitting.")
            elif len(reasoning.strip()) < 25:
                st.warning("Add a short evidence-based justification (at least 25 characters) before submitting. The text will be recorded, not automatically graded.")
            else:
                st.session_state.s002_diagnosis = diagnosis
                st.session_state.s002_reasoning = reasoning
                st.session_state.s002_completed = utc_now()
                record_event("S002",student,st.session_state.s002_started,
                             st.session_state.s002_completed,"diagnosis_submitted",
                             {"diagnosis":diagnosis,"reasoning":reasoning})
                st.rerun()
    else:
        report = build_report(student, mode, st.session_state.s002_started,
                              st.session_state.s002_completed, actions,
                              st.session_state.s002_diagnosis,
                              st.session_state.s002_reasoning)
        metric = report["metrics"]
        if metric["diagnosis_correct"]:
            st.success("Correct fault identified for this synthetic scenario.")
        else:
            st.error("Your final diagnosis does not match this synthetic scenario's hidden fault.")
        st.subheader("Training assessment")
        a,b,c,d = st.columns(4)
        a.metric("Score", f"{metric['score']} / 100")
        b.metric("Relevant evidence", f"{metric['evidence_points']} / 35")
        c.metric("Investigation efficiency", f"{metric['efficiency_points']} / 15")
        d.metric("Completion time", duration_text(st.session_state.s002_started, st.session_state.s002_completed))
        st.write("**Scenario outcome:** " + CASE["outcome"])
        st.caption("Rubric: 50 points for a correct diagnosis, up to 35 for useful evidence, and up to 15 for efficiency. The free-text justification is stored but not auto-graded. A higher score is not proof of real-aircraft competence.")
        try:
            newly_saved = save_report(report)
            if newly_saved:
                record_event("S002",student,st.session_state.s002_started,st.session_state.s002_completed,
                             "completed",{"score":metric["score"],"max_score":100})
            st.caption("Attempt saved in local student progress history. Exports remain available.")
        except Exception as exc:
            st.warning(f"Could not save this attempt locally: {exc}. Download your reports instead.")
        st.subheader("Download your assessment")
        st.download_button("📄 Download Student Performance Report (PDF)", data=build_assessment_pdf(report),
                           file_name="scenario_002_student_assessment.pdf", mime="application/pdf", type="primary",
                           use_container_width=True)
        st.download_button("Download assessment (JSON)", data=json.dumps(report, indent=2),
                           file_name="scenario_002_report.json", mime="application/json")
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=["timestamp_utc", "test_id", "label", "result", "interpretation", "classification", "evidence_points"])
        writer.writeheader()
        writer.writerows(actions)
        st.download_button("Download diagnostic evidence (CSV)", data=buffer.getvalue(),
                           file_name="scenario_002_evidence.csv", mime="text/csv")
        st.caption("This report is also stored locally against the locked Nilai University student ID.")

"""Legacy Scenario 1, retained from the previously tested PDF-upgrade build."""

def render_scenario1():
    """A320 fault-isolation educational prototype with downloadable PDF assessment."""
    import csv
    import io
    import json
    from datetime import datetime, timezone

    import streamlit as st
    from pdf_report import build_assessment_pdf
    from scenario_engine import SCENARIO, ORDER, evaluate, summary
    from attempt_store import record_event, save_report
    from new_investigation_engine import duration_text

    SCENARIO_META = {
        "id": "S001",
        "name": "Cabin loudspeaker - no audio output",
        "ata_chapter": "23",
        "simulated_outcome": (
            "The training scenario ultimately identified an interconnection integrity "
            "failure affecting the speaker group. After a simulated correction, the "
            "repeat functional check indicated restored output. This is a synthetic "
            "educational result, not an actual aircraft diagnosis."
        ),
    }

    student = st.session_state.get("locked_student_id", "")
    if not student:
        st.error("Return to the opening screen and enter your Nilai University student ID before starting.")
        return
    from interface import banner
    banner('S001 · ATA 23 · Communications', 'Cabin loudspeaker audio failure')
    st.caption("Training only. All observations are simulated. Use approved aircraft-specific documentation for real maintenance.")

    if "stage" not in st.session_state:
        st.session_state.stage = ORDER[0]
        st.session_state.history = []
        st.session_state.last = None
        st.session_state.await_continue = False
        st.session_state.started = datetime.now(timezone.utc).isoformat()
        st.session_state.completed = None
        record_event("S001",student,st.session_state.started,st.session_state.started,"started")
    if "completed" not in st.session_state:  # compatibility with saved older sessions
        st.session_state.completed = None

    with st.sidebar:
        st.header("Session")
        st.caption("Nilai University student ID: **" + student + "** (locked for this attempt)")
        st.caption("Elapsed time: " + duration_text(st.session_state.started, st.session_state.completed or datetime.now(timezone.utc).isoformat()))
        stats = summary(st.session_state.history)
        st.metric("Score", f"{stats['score']} / {stats['max_score']}")
        st.metric("Wrong selections", stats["total_errors"])
        st.progress(stats["completed"] / stats["total_stages"])
        st.caption(f"Completed stages: {stats['completed']} / {stats['total_stages']}")
        if st.button("Restart scenario", use_container_width=True):
            if st.session_state.completed is None:
                record_event("S001",student,st.session_state.started,datetime.now(timezone.utc).isoformat(),
                             "restarted_unfinished",{"decisions":len(st.session_state.history)})
            for key in ("stage", "history", "last", "await_continue", "started", "completed"):
                st.session_state.pop(key, None)
            st.rerun()

    st.subheader("Fault report")
    st.info("A cabin report states that audio output is absent from one or two loudspeakers in a neighbouring group. Select the best next diagnostic decision at each stage. The underlying simulated cause is deliberately hidden.")

    key = st.session_state.stage
    if key is not None:
        stage = SCENARIO[key]
        st.subheader(stage.title)
        st.write(stage.prompt)
        if not st.session_state.await_continue:
            with st.form(f"form_{key}_{len(st.session_state.history)}"):
                selection = st.radio("Choose your diagnostic action", [c.label for c in stage.choices], index=None)
                # Form selections are only submitted when the submit button is clicked.
                # Disabling the button based on `selection is None` makes it unusable.
                submitted = st.form_submit_button("Check decision", type="primary")
            if submitted:
                if selection is None:
                    st.warning("Please select a diagnostic action before checking your decision.")
                else:
                    idx = [c.label for c in stage.choices].index(selection)
                    outcome = evaluate(key, idx)
                    entry = {
                        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                        "stage": key, "stage_title": stage.title,
                        "choice": selection, "correct": outcome["correct"],
                        "category": outcome["category"], "feedback": outcome["feedback"],
                    }
                    st.session_state.history.append(entry)
                    record_event("S001",student,st.session_state.started,entry["timestamp_utc"],
                                 "diagnostic_decision",entry)
                    st.session_state.last = outcome
                    st.session_state.await_continue = outcome["correct"]
                    st.rerun()
        if st.session_state.last:
            result = st.session_state.last
            if result["correct"]:
                st.success("Correct decision. " + result["feedback"])
                st.info("Simulated observation: " + result["observation"])
                button_label = "Finish scenario and view report" if result["next_stage"] is None else "Continue to next stage →"
                if st.button(button_label, type="primary"):
                    st.session_state.stage = result["next_stage"]
                    if st.session_state.stage is None:
                        st.session_state.completed = datetime.now(timezone.utc).isoformat()
                    st.session_state.last = None
                    st.session_state.await_continue = False
                    st.rerun()
            else:
                st.error("Not the preferred next action. " + result["feedback"])
                st.caption("You can retry. This wrong selection is recorded (−2 stage points).")
    else:
        st.success("Scenario completed. You have completed the full decision path and simulated close-up.")
        results = summary(st.session_state.history)
        st.metric("Final score", f"{results['score']} / {results['max_score']}")
        st.metric("Incorrect decisions", results["total_errors"])
        st.subheader("Recurring mistake categories")
        if results["mistakes"]:
            st.bar_chart(results["mistakes"])
        else:
            st.write("No incorrect selections recorded.")
        st.subheader("Decision history")
        st.dataframe(st.session_state.history, use_container_width=True, hide_index=True)

        # Freeze the completed timestamp once: report duration will not change after reload.
        if st.session_state.completed is None:
            st.session_state.completed = datetime.now(timezone.utc).isoformat()

        report = {
            "schema_version": "1.1", "scenario_id": SCENARIO_META["id"],
            "scenario": SCENARIO_META,
            "student_id": student, "started_utc": st.session_state.started,
            "completed_utc": st.session_state.completed, "metrics": results,
            "decisions": st.session_state.history,
        }
        try:
            newly_saved = save_report(report)
            if newly_saved:
                record_event("S001",student,st.session_state.started,st.session_state.completed,
                             "completed",{"score":results["score"],"max_score":results["max_score"]})
            st.caption("This completed attempt has been saved to the local results history. Your PDF, JSON and CSV downloads are still available.")
        except Exception as exc:
            st.warning(f"Could not save this attempt locally: {exc}. Download the report instead.")
        st.subheader("Download your assessment")
        st.caption("The PDF is a readable report; JSON and CSV remain available. This completed attempt is also saved in the local database under the locked student ID.")
        st.download_button(
            "📄 Download Student Performance Report (PDF)",
            data=build_assessment_pdf(report),
            file_name="scenario_001_student_assessment.pdf",
            mime="application/pdf", type="primary",
            use_container_width=True,
        )
        st.download_button("Download assessment report (JSON)", data=json.dumps(report, indent=2),
                           file_name="scenario_001_report.json", mime="application/json")
        buffer = io.StringIO()
        fields = ["timestamp_utc", "stage", "stage_title", "choice", "correct", "category", "feedback"]
        writer = csv.DictWriter(buffer, fieldnames=fields)
        writer.writeheader()
        writer.writerows(st.session_state.history)
        st.download_button("Download decisions (CSV)", buffer.getvalue(),
                           file_name="scenario_001_decisions.csv", mime="text/csv")

    # Reuse existing results from an older prototype without replaying the scenario.
    with st.expander("Already downloaded a JSON report? Convert it to PDF"):
        uploaded = st.file_uploader("Select your previous scenario_001_report.json file", type=["json"], key="earlier_json")
        if uploaded is not None:
            try:
                previous = json.loads(uploaded.getvalue().decode("utf-8"))
                if not isinstance(previous, dict) or not isinstance(previous.get("metrics"), dict) or not isinstance(previous.get("decisions"), list):
                    raise ValueError("This file is not a valid simulator assessment JSON report.")
                # Original Scenario 001 JSON files predate scenario metadata.
                if previous.get("scenario_id") == "S001" and "scenario" not in previous:
                    previous["scenario"] = SCENARIO_META
                st.success("Previous results loaded. You can download the PDF without replaying the scenario.")
                st.download_button(
                    "Download PDF from saved JSON",
                    data=build_assessment_pdf(previous),
                    file_name=f"{previous.get('scenario_id', 'scenario')}_imported_assessment.pdf",
                    mime="application/pdf",
                    key="imported_pdf_download",
                )
            except (UnicodeError, json.JSONDecodeError, ValueError, TypeError, KeyError, AttributeError) as err:
                st.error(f"Could not read this report: {err}")

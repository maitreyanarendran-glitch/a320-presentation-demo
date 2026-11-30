"""Four educational A320 cases with required Nilai University ID and instructor results."""
from __future__ import annotations
import csv
import hmac
import io
import os

import streamlit as st
from interface import banner
from attempt_store import (normalize_student_id, student_attempts, activity_history,
                           all_attempts, first_second_summary, first_second_cohort)

st.set_page_config(page_title='A320 Avionics Fault Isolation Trainer', page_icon='✈️', layout='wide')

CATALOG = [
    {'id':'S001','name':'Cabin loudspeaker audio failure','ata':'ATA 23',
     'description':'Seven-stage guided fault isolation; 70-point scoring and PDF feedback.'},
    {'id':'S002','name':'Loss of VHF1 Communication','ata':'ATA 23',
     'description':'Identify a hidden RF-chain fault using simulated diagnostic evidence.'},
    {'id':'S003','name':'GPS PRIMARY LOST on the ND','ata':'ATA 34',
     'description':'Evaluate GPS-source selection, receiver indications, reception and IR drift.'},
    {'id':'S004','name':'Automatic IR alignment fault','ata':'ATA 34',
     'description':'Investigate IR alignment and identify the most likely simulated cause.'},
]

if 'active_scenario' not in st.session_state:
    st.session_state.active_scenario = None


def _to_csv(rows):
    if not rows:
        return ''
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    for row in rows:
        w.writerow(row)
    return f.getvalue()


def _reset_case(case_id):
    # A new launch always creates a fresh, independently scored attempt. This also
    # stops a second student accidentally inheriting another student's prior results.
    if case_id == 'S001':
        keys = ('stage','history','last','await_continue','started','completed',
                'earlier_json','student')
    elif case_id == 'S002':
        keys = ('s002_actions','s002_started','s002_completed','s002_diagnosis',
                's002_reasoning','s002_test','s002_mode','s002_student')
    else:
        prefix = case_id.lower() + '_'
        keys = tuple(prefix + s for s in ('actions','started','completed','diagnosis',
                         'reasoning','student','mode','test','start_logged'))
    for key in keys:
        st.session_state.pop(key, None)


def _log_exit():
    active = st.session_state.get('active_scenario')
    student = st.session_state.get('locked_student_id')
    if not active or not student:
        return
    if active == 'S001':
        started, completed = st.session_state.get('started'),st.session_state.get('completed')
    else:
        prefix = active.lower() + '_'
        started, completed = st.session_state.get(prefix+'started'),st.session_state.get(prefix+'completed')
    if started and not completed:
        try:
            from attempt_store import record_event
            from datetime import datetime, timezone
            record_event(active, student, started, datetime.now(timezone.utc).isoformat(),
                         'left_unfinished', {'reason':'Returned to scenario selection'})
        except Exception:
            pass  # Existing recorded checks are preserved, even if this event cannot be written.


def home():
    _log_exit()
    st.session_state.active_scenario = None
    st.session_state.pop('locked_student_id', None)
    st.session_state.instructor_authenticated = False
    st.session_state.student_id_input = ''
    st.session_state.recording_acknowledged = False


def launch(case_id):
    try:
        student_id = normalize_student_id(st.session_state.get('student_id_input',''))
    except ValueError:
        return
    if not st.session_state.get('recording_acknowledged', False):
        return
    _reset_case(case_id)
    st.session_state.instructor_authenticated = False
    st.session_state.locked_student_id = student_id
    st.session_state.active_scenario = case_id
    st.session_state.student_id_input = ''
    st.session_state.recording_acknowledged = False


def card(case, can_start):
    with st.container(border=True):
        st.caption(case['id'] + ' · ' + case['ata'])
        st.subheader(case['name'])
        st.write(case['description'])
        st.button('Start '+case['id'], key='start_'+case['id'], type='primary',
                  on_click=launch, args=(case['id'],),
                  disabled=not can_start, use_container_width=True)


def instructor_panel():
    with st.expander('Instructor results and first-vs-second attempt comparisons'):
        stored_password = os.environ.get('A320_INSTRUCTOR_PASSWORD','')
        if not stored_password:
            st.info('Instructor dashboard is disabled until its password is configured on this computer. See INSTRUCTOR_SETUP.md in the project folder.')
            return
        if not st.session_state.get('instructor_authenticated',False):
            with st.form('instructor_login'):
                candidate = st.text_input('Instructor password', type='password')
                login = st.form_submit_button('Unlock instructor dashboard')
            if login:
                if hmac.compare_digest(candidate, stored_password):
                    st.session_state.instructor_authenticated = True
                    st.rerun()
                else:
                    st.error('Password incorrect.')
            return
        st.button('Lock instructor dashboard', on_click=lambda: st.session_state.update(instructor_authenticated=False))
        student_lookup = st.text_input('Look up one Nilai University student ID', key='instructor_lookup')
        if student_lookup.strip():
            try:
                rows = student_attempts(student_lookup)
                activity = activity_history(student_lookup)
            except ValueError as exc:
                st.warning(str(exc))
                rows, activity = [], []
            if rows:
                st.subheader('Completed attempts by scenario')
                st.dataframe(rows, hide_index=True, use_container_width=True)
                summary = first_second_summary(rows)
                st.subheader('Attempt 1 versus Attempt 2 — same defect')
                st.dataframe(summary, hide_index=True, use_container_width=True)
                for item in summary:
                    with st.container(border=True):
                        st.markdown('**'+item['Scenario']+'**')
                        if item['Attempt 2 (%)'] is None:
                            st.caption('Only one completed attempt. Awaiting Attempt 2.')
                            continue
                        a,b,c = st.columns(3)
                        a.metric('Score on attempt 2',f"{item['Attempt 2 (%)']:.1f}%",
                                 delta=f"{item['Score change (percentage points)']:+.1f} percentage points")
                        b.metric('Completion time on attempt 2',f"{item['Attempt 2 time (s)']} s",
                                 delta=f"{abs(item['Time saved (s)'])} s {'faster' if item['Time saved (s)'] >= 0 else 'slower'}",
                                 delta_color='normal' if item['Time saved (s)'] >= 0 else 'inverse')
                        c.metric('Mistakes on attempt 2', str(item['Attempt 2 mistakes']),
                                 delta=f"{abs(item['Mistakes reduced'])} {'fewer' if item['Mistakes reduced'] >= 0 else 'more'}",
                                 delta_color='normal' if item['Mistakes reduced'] >= 0 else 'inverse')
                        st.caption(f"Attempt 1: {item['Attempt 1 (%)']}%, {item['Attempt 1 time (s)']} s, {item['Attempt 1 mistakes']} mistakes. "
                                   'Positive score change, time saved and fewer mistakes indicate improvement.')
                st.download_button('Export this student’s completed attempts (CSV)',_to_csv(rows),
                                   file_name='student_attempts.csv',mime='text/csv')
                st.download_button('Export this student’s first-vs-second comparison (CSV)',
                                   _to_csv(summary),file_name='student_first_second.csv',mime='text/csv')
            else:
                st.info('No completed attempts saved under this ID yet.')
            if activity:
                st.subheader('Recorded investigation activity (including unfinished attempts)')
                st.dataframe(activity,hide_index=True,use_container_width=True)
                st.download_button('Export this student’s activity log (CSV)',_to_csv(activity),
                                   file_name='student_activity.csv',mime='text/csv')
            else:
                st.caption('No activity records for this ID in this version.')
        st.divider()
        st.subheader('Cohort exports for evaluation')
        st.caption('These contain actual student IDs; store them securely and do not publish identifiable records.')
        all_rows = all_attempts()
        if all_rows:
            cohort = first_second_cohort()
            st.write(f'{len(all_rows)} completed attempts from {len({r["Student ID"] for r in all_rows})} student IDs.')
            st.download_button('Export all completed attempts (CSV)',_to_csv(all_rows),
                               file_name='cohort_all_attempts.csv',mime='text/csv')
            st.download_button('Export all first-vs-second comparisons (CSV)',_to_csv(cohort),
                               file_name='cohort_first_second_comparisons.csv',mime='text/csv')
        else:
            st.caption('No completed attempts yet.')
        st.caption('Results are descriptive measures from fixed synthetic exercises. Retesting the same case can produce practice effects.')


active = st.session_state.active_scenario
if active is None:
    banner('Nilai University · Aircraft Maintenance Engineering', 'A320 Avionics Fault Isolation Trainer')
    setup, scenarios = st.columns([1, 2], gap='large')
    with setup:
        st.subheader('Student session')
        entered = st.text_input('Nilai University student ID',key='student_id_input',
                                placeholder='Enter your own assigned ID (not your name)')
        try:
            clean = normalize_student_id(entered)
            id_valid = True
            st.caption('ID to be recorded: ' + clean + ' · IDs are treated as text to preserve leading zeroes.')
        except ValueError:
            id_valid = False
            if entered.strip():
                st.warning('Use 4–24 letters/digits (hyphen or underscore allowed). Check the ID before starting.')
        st.checkbox('I understand my diagnostic actions and assessment results will be stored under this ID for university project evaluation.',
                    key='recording_acknowledged')
        ready = id_valid and st.session_state.get('recording_acknowledged',False)
        if not ready:
            st.caption('Enter your student ID and acknowledge recording to activate the scenario buttons.')
        st.caption('Educational simulation with fictional observations. Use approved documentation for real aircraft maintenance.')
    with scenarios:
        st.subheader('Choose a scenario')
        for start in (0, 2):
            for col, case in zip(st.columns(2), CATALOG[start:start + 2]):
                with col:
                    card(case, ready)
        st.caption('S001 is scored out of 70. S002–S004 are scored out of 100. Use percentages to compare attempts.')
    instructor_panel()
else:
    with st.sidebar:
        st.button('← Back to scenario selection',on_click=home,use_container_width=True)
        st.caption('Currently selected: '+active)
        st.caption('Student ID locked for this attempt: '+st.session_state.get('locked_student_id',''))
    if active == 'S001':
        from scenario1_page import render_scenario1
        render_scenario1()
    elif active == 'S002':
        from scenario2_page import render_scenario2
        render_scenario2()
    elif active in ('S003','S004'):
        from new_investigation_page import render_investigation
        render_investigation(active)
    else:
        home()
        st.rerun()

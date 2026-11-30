"""Scenario 3 / Scenario 4 evidence-led investigations with reports and timing."""
from __future__ import annotations
import csv
import io
import json
import streamlit as st

from investigation_pdf import build_assessment_pdf
from new_cases import CASES
from new_investigation_engine import utc_now, checks_for, build_report, duration_text
from attempt_store import record_event, save_report


def _keys(case_id):
    p = case_id.lower()
    return {field: f'{p}_{field}' for field in
            ('actions', 'started', 'completed', 'diagnosis', 'reasoning', 'student', 'mode', 'test')}


def _initialize(case_id, student):
    keys = _keys(case_id)
    for field, value in (
        ('actions', []), ('started', utc_now()), ('completed', None),
        ('diagnosis', None), ('reasoning', ''),
    ):
        if keys[field] not in st.session_state:
            st.session_state[keys[field]] = value
    if not st.session_state.get(f"{case_id.lower()}_start_logged", False):
        record_event(case_id,student,st.session_state[keys["started"]],
                     st.session_state[keys["started"]],"started")
        st.session_state[f"{case_id.lower()}_start_logged"] = True
    return keys


def _session_duration(keys):
    return duration_text(st.session_state[keys['started']],
                         st.session_state[keys['completed']] or utc_now())


def render_investigation(case_id):
    student = st.session_state.get("locked_student_id", "")
    if not student:
        st.error("Return to the opening screen and enter your student ID.")
        return
    case = CASES[case_id]
    keys = _initialize(case_id,student)
    checks = checks_for(case_id)
    current = st.session_state
    completed = current[keys['completed']] is not None
    actions = current[keys['actions']]

    from interface import banner
    banner(f"{case_id} · ATA {case['ata_chapter']} · Navigation", case['name'])
    st.caption("Training only. All observations are simulated. Use approved aircraft-specific documentation for real maintenance.")

    with st.sidebar:
        st.header(f'{case_id} session')
        st.caption("Nilai University student ID: **" + student + "** (locked for this attempt)")
        mode = st.radio('Mode', ['Guided Practice', 'Independent Assessment'],
                        key=keys['mode'], disabled=bool(actions) or completed,
                        help='In Guided Practice, educational interpretations are shown as you collect evidence. In Independent Assessment, explanations appear after final submission.')
        st.metric('Checks reviewed', len(actions))
        st.caption(f"Elapsed time: {_session_duration(keys)} (updates when you interact)")
        if st.button(f'Restart {case_id}', use_container_width=True, key=f'{case_id}_restart'):
            if not completed:
                record_event(case_id,student,current[keys['started']],utc_now(),
                             'restarted_unfinished',{'checks':len(actions)})
            current.pop(f'{case_id.lower()}_start_logged',None)
            for field in ('actions', 'started', 'completed', 'diagnosis', 'reasoning', 'test'):
                current.pop(keys[field], None)
            st.rerun()

    st.subheader('Pilot / maintenance defect report')
    st.info(case['report'])
    st.write('**Task:** Choose useful checks, interpret the simulated evidence, then submit a final fault diagnosis with your reasoning. The underlying cause remains hidden until submission.')

    workbench, evidence = st.columns([1, 1], gap='large') if not completed else (None, st.container())
    if not completed:
        with workbench:
            st.subheader('Diagnostic workbench')
            completed_ids = {action['test_id'] for action in actions}
            available = [c for c in checks if c['id'] not in completed_ids]
            if available:
                choices = {check['name']: check for check in available}
                selected = st.selectbox('Choose one diagnostic check to run',
                                        ['Select a check…'] + list(choices), key=keys['test'])
                if st.button('Run simulated diagnostic check', type='primary', key=f'{case_id}_run'):
                    if selected not in choices:
                        st.warning('Select a check to continue.')
                    else:
                        check = choices[selected]
                        entry = {
                            'timestamp_utc': utc_now(),
                            'test_id': check['id'], 'label': check['name'],
                            'result': check['observation'], 'interpretation': check['explanation'],
                            'classification': check['classification'],
                            'evidence_points': check['evidence_points'],
                        }
                        actions.append(entry)
                        record_event(case_id,student,current[keys['started']],entry['timestamp_utc'],
                                     'diagnostic_check',entry)
                        st.rerun()
            else:
                st.info('All checks have been reviewed. Choose the most probable fault cause below.')

    with evidence:
        if actions:
            st.subheader('Evidence collected')
            for i, action in enumerate(actions, 1):
                with st.expander(f"{i}. {action['label']}", expanded=(i == len(actions))):
                    st.write('**Simulated observation:** ' + action['result'])
                    if mode == 'Guided Practice' or completed:
                        st.caption('Educational interpretation: ' + action['interpretation'])
            st.caption(f'{len(actions)} distinct checks recorded. No real aircraft testing was performed.')

        elif not completed:
            st.subheader('Evidence collected')
            st.caption('Run a simulated check to see its observation here.')

    if not completed:
        st.subheader('Final diagnosis')
        if len(actions) < 3:
            st.info('You must gather at least three simulated checks before submitting a final diagnosis.')
        with st.form(f'{case_id}_final_form'):
            diagnosis = st.radio('What best explains the defect in this training case?',
                                 case['diagnoses'], index=None)
            reasoning = st.text_area('Explain the diagnostic evidence that supports your choice',
                                     height=110, placeholder='Identify the checks you relied on and which alternatives they ruled out…')
            submitted = st.form_submit_button('Submit final diagnosis', type='primary',
                                              disabled=len(actions) < 3)
        if submitted:
            if diagnosis is None:
                st.warning('Select your suspected cause before submitting.')
            elif len(reasoning.strip()) < 25:
                st.warning('Explain your diagnosis using the evidence collected (at least 25 characters). The text is recorded, not automatically graded.')
            else:
                current[keys['diagnosis']] = diagnosis
                current[keys['reasoning']] = reasoning.strip()
                current[keys['completed']] = utc_now()
                record_event(case_id,student,current[keys['started']],current[keys['completed']],
                             'diagnosis_submitted',{'diagnosis':diagnosis,'reasoning':reasoning.strip()})
                st.rerun()
        return

    report = build_report(case_id, student, mode,
                          current[keys['started']], current[keys['completed']],
                          actions, current[keys['diagnosis']], current[keys['reasoning']])
    metric = report['metrics']
    if metric['diagnosis_correct']:
        st.success('Your diagnosis matches the root cause of this fictional training case.')
    else:
        st.error('Your selected cause does not match the hidden cause of this fictional training case.')

    st.subheader('Performance assessment')
    row1 = st.columns(4)
    row1[0].metric('Total score', f"{metric['score']} / 100")
    row1[1].metric('Final diagnosis', 'Correct' if metric['diagnosis_correct'] else 'Incorrect')
    row1[2].metric('Checks reviewed', metric['checks_completed'])
    row1[3].metric('Completion time', _session_duration(keys))
    row2 = st.columns(3)
    row2[0].metric('Evidence quality', f"{metric['evidence_points']} / 35")
    row2[1].metric('Investigation efficiency', f"{metric['efficiency_points']} / 15")
    row2[2].metric('Mistakes', metric['total_errors'])
    st.write('**Simulated case outcome:** ' + case['simulated_outcome'])
    st.caption('Scoring: 50 for correct diagnosis, up to 35 for relevant evidence, up to 15 for efficient test selection. Time is measured and reported but does not currently affect points.')

    st.subheader('Learning feedback')
    if not metric['diagnosis_correct']:
        st.write('Compare your conclusion with the revealed simulated outcome. Which observations ruled out your chosen diagnosis?')
    if metric['evidence_points'] < 25:
        st.write('Focus on stronger discriminating evidence rather than relying on a single symptom or indication.')
    if metric['low_value_actions']:
        st.write('Review whether low-value checks could have been avoided with earlier interpretation of the evidence.')
    if metric['premature_actions']:
        st.write('Avoid unsupported component-replacement recommendations before collecting relevant evidence.')
    if not current[keys['reasoning']]:
        st.write('On your next attempt, write a justification connecting the observed evidence to the selected fault.')
    if metric['score'] == 100:
        st.write('Strong performance in this fixed training case. Try Independent Assessment to check whether your reasoning transfers without guidance.')

    try:
        newly_saved = save_report(report)
        if newly_saved:
            record_event(case_id,student,current[keys["started"]],current[keys["completed"]],
                         "completed",{"score":metric["score"],"max_score":100})
        st.caption('Attempt saved in local student progress history. Exports remain available.')
    except Exception as exc:
        st.warning(f'Could not save this attempt locally: {exc}. Download your reports instead.')

    st.subheader('Download assessment and feedback')
    st.download_button('📄 Download Student Assessment (PDF)',
                       data=build_assessment_pdf(report),
                       file_name=f'{case_id.lower()}_student_assessment.pdf',
                       mime='application/pdf', type='primary', use_container_width=True)
    st.download_button('Download full report (JSON)',
                       data=json.dumps(report, indent=2),
                       file_name=f'{case_id.lower()}_report.json', mime='application/json')
    out = io.StringIO()
    fields = ['timestamp_utc','test_id','label','result','interpretation','classification','evidence_points']
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    writer.writerows(actions)
    st.download_button('Download evidence log (CSV)', data=out.getvalue(),
                       file_name=f'{case_id.lower()}_evidence.csv', mime='text/csv')
    st.caption('This assessment and the recorded checks are saved locally against the locked Nilai University student ID.')

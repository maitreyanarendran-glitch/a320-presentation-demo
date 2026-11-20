import streamlit as st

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


def home():
    st.session_state.active_scenario = None


def launch(case_id):
    st.session_state.clear()
    st.session_state.guest = True
    st.session_state.active_scenario = case_id


def card(case, can_start):
    with st.container(border=True):
        st.caption(case['id'] + ' · ' + case['ata'])
        st.subheader(case['name'])
        st.write(case['description'])
        st.button('Start '+case['id'], key='start_'+case['id'], type='primary',
                  on_click=launch, args=(case['id'],),
                  disabled=not can_start, use_container_width=True)


st.session_state.setdefault('guest', False)
active = st.session_state.active_scenario
if active is None:
    st.title('A320 Avionics Fault Isolation Trainer')
    st.caption('Educational simulation for aircraft maintenance students and trainee technicians.')
    if not st.session_state.guest:
        st.write('Investigate a simulated aircraft defect and download your assessment.')
        st.button('Try as a guest', type='primary', on_click=lambda: st.session_state.update(guest=True))
    else:
        st.subheader('Choose a training scenario')
        for case in CATALOG:
            card(case, True)
else:
    st.button('← Back to scenario selection', on_click=home)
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

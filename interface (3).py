from base64 import b64encode
from html import escape

import streamlit as st


def banner(context, heading):
    st.markdown(
        """
        <style>
        .block-container {max-width: 78rem; padding-top: 3.6rem;}
        .trainer-banner {background: #132f43; border-left: 6px solid #49c8bd;
            padding: clamp(1rem,2.4vw,2rem); border-radius: .75rem; margin-bottom: 1rem;}
        .trainer-banner p {color: #a7e5df; font-size: .85rem; letter-spacing: .06em;
            font-weight: 650; margin: 0 0 .45rem;}
        .trainer-banner h1 {color: #fff; font-size: clamp(1.65rem,3vw,2.55rem);
            line-height: 1.15; padding: 0; margin: 0;}
        [data-testid="stVerticalBlockBorderWrapper"] {border-radius: .75rem;}
        </style>
        """
        + f'<header class="trainer-banner"><p>{escape(context)}</p>'
          f'<h1>{escape(heading)}</h1></header>',
        unsafe_allow_html=True,
    )

    case_id = context.split(' · ', 1)[0]
    if case_id == 'S002':
        compared = any(action.get('test_id') == 'comparison'
                       for action in st.session_state.get('s002_actions', []))
        vhf_reference(compared)
    elif case_id in SYSTEM_MAPS:
        system_reference(case_id)


# The connections summarise the fictional cases; they are not wiring routes.
SYSTEM_MAPS = {
    'S001': ('Cabin audio distribution',
             [('Audio interface', 'Shared output'), ('Distribution path', 'Local connection'),
              ('Speaker A', 'Cabin output'), ('Speaker B', 'Cabin output')],
             [(0, 1), (1, 2), (1, 3)], 'branch',
             'Trace the shared audio path before comparing the two speaker outputs.'),
    'S003': ('Navigation source and display',
             [('GPS receiver', 'Satellite position'), ('Inertial reference', 'Inertial position'),
              ('Navigation logic', 'Source selection'), ('Navigation display', 'Crew indication')],
             [(0, 2), (1, 2), (2, 3)], 'merge',
             'A receiver observation and a display message describe different parts of this simulated system.'),
    'S004': ('Inertial reference alignment',
             [('Alignment inputs', 'Position and conditions'), ('IR 1', 'Alignment status'),
              ('IR 2', 'Alignment status'), ('IR 3', 'Alignment status')],
             [(0, 1), (0, 2), (0, 3)], 'parallel',
             'Compare the three alignment indications under the same simulated conditions.'),
}

POSITIONS = {
    'branch': [(8, 50), (324, 50), (686, 8), (686, 92)],
    'merge': [(8, 8), (8, 92), (324, 50), (686, 50)],
    'parallel': [(8, 88), (686, 8), (686, 88), (686, 168)],
}


def system_reference(case_id):
    title, nodes, links, layout, caption = SYSTEM_MAPS[case_id]
    positions = POSITIONS[layout]
    height = max(y for x, y in positions) + 82
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-label="{escape(title)}" viewBox="0 0 890 {height}" '
             'style="display:block;width:100%;min-width:600px">']
    for source, dest in links:
        x, y = positions[source]
        end_x, end_y = positions[dest]
        mid = (x + 196 + end_x) // 2
        parts.append(f'<path d="M{x+196} {y+33} H{mid} V{end_y+33} H{end_x}" '
                     'fill="none" stroke="#61c3bc" stroke-width="3"/>')
    for (label, detail), (x, y) in zip(nodes, positions):
        parts.append(f'<rect x="{x}" y="{y}" width="196" height="66" rx="8" '
                     'fill="#173749" stroke="#78c9c2"/>')
        for words, offset, colour, size in [(label, 28, '#ffffff', 18), (detail, 50, '#b8dfda', 15)]:
            parts.append(f'<text x="{x+98}" y="{y+offset}" text-anchor="middle" '
                         f'fill="{colour}" font-family="sans-serif" font-size="{size}">{escape(words)}</text>')
    parts.append('</svg>')
    with st.expander('System diagram · ' + title):
        st.markdown('<div style="overflow-x:auto;background:#102938;border-radius:8px;padding:10px">'
                    + ''.join(parts) + '</div>', unsafe_allow_html=True)
        st.caption('Simplified training diagram. ' + caption)


def vhf_reference(compared):
    rows = []
    for radio, offset, result in [(1, 0, 'unsuccessful'), (2, 96, 'successful')]:
        status = f'Communication {result}' if compared else 'Awaiting comparison'
        colour = ('#ffd592' if radio == 1 else '#90e4cd') if compared else '#b6cbd3'
        rows.append(f"""
        <g transform="translate(0,{offset})">
          <g stroke="#8bb6c3" stroke-width="2" fill="none">
            <rect x="185" y="34" width="135" height="50" rx="5"/>
            <path d="M320 59H558V29 M545 30L558 43L571 30"/>
            <path d="M197 46h24v10h-24z M197 65h23 M197 70h23"/>
          </g>
          <g fill="#edf6fa">
            <text x="231" y="55" font-weight="bold">VHF {radio}</text>
            <text x="231" y="73" font-size="13">Transceiver</text>
            <text x="430" y="50" text-anchor="middle">Coaxial feeder</text>
            <text x="558" y="81" text-anchor="middle">Antenna</text>
          </g>
          <text x="626" y="64" fill="{colour}">{status}</text>
        </g>""")
    svg = ('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 200"
        font-family="Arial,sans-serif" font-size="16">
        <rect width="850" height="200" rx="10" fill="#132f43"/>
        <path d="M124 107H151 M151 59V155 M151 59H185 M151 155H185"
              stroke="#8bb6c3" stroke-width="2" fill="none"/>
        <rect x="12" y="82" width="112" height="50" rx="5" stroke="#8bb6c3" fill="none"/>
        <g fill="#eef7fa" text-anchor="middle"><text x="68" y="103">Crew audio</text>
        <text x="68" y="122">selection</text></g>
        <text x="626" y="25" font-size="13" fill="#a5cec9">COMPARISON RESULT</text>'''
        + ''.join(rows) + '</svg>')
    data = b64encode(svg.encode()).decode('ascii')
    description = ('VHF 1 communication unsuccessful. VHF 2 communication successful.'
                   if compared else 'Both paths await the simulated comparison.')
    with st.expander('System diagram · VHF communication path', expanded=True):
        st.markdown(
            '<div style="overflow-x:auto"><img style="width:100%;min-width:680px;display:block" '
            f'alt="Shared crew audio selection with separate transceivers, feeders and antennas. {description}" '
            f'src="data:image/svg+xml;base64,{data}"></div>', unsafe_allow_html=True)
        st.caption('Simplified training diagram. Both radios are compared using the same crew audio selection.')

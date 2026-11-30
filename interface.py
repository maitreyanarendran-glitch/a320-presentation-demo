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

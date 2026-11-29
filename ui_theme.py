"""
LearnPilot AI - Stage 10B
Professional UI Theme
"""

import streamlit as st


def apply_global_theme():

    st.markdown("""
    <style>

    /* MAIN APPLICATION */

    [data-testid="stMainBlockContainer"] {
        max-width: 1440px;
        padding-top: 2.5rem;
    }

    /* SIDEBAR NAVIGATION */

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 0.25rem;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 0.35rem 0.5rem;
        border-radius: 0.5rem;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(129, 140, 248, 0.18);
    }

    /* PROFESSIONAL METRIC CARDS */

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #DCE3EE;
        border-radius: 14px;
        padding: 1rem;
        box-shadow: 0 3px 12px rgba(20, 33, 61, 0.05);
    }

    [data-testid="stMetricValue"] {
        color: #3730A3;
        font-weight: 700;
        font-size: clamp(1.2rem, 2.5vw, 1.8rem);
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        overflow-wrap: anywhere;
    }

    [data-testid="stMetricValue"] > div {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        overflow-wrap: anywhere;
    }

    [data-testid="stMetricLabel"] {
        white-space: normal !important;
    }

    [data-testid="stMetricLabel"] p {
        white-space: normal !important;
        overflow-wrap: anywhere;
    }

    [data-testid="stMetric"] {
        min-width: 0;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px;
    }

    /* BUTTONS */

    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button {
        border-radius: 9px;
        font-weight: 600;
    }

    /* EXPANDABLE SECTIONS */

    [data-testid="stExpander"] {
        border-radius: 10px;
    }

    /* APPLICATION BRAND HEADER */

    .lp-hero {
        background: linear-gradient(
            115deg,
            #14213D,
            #3730A3
        );
        color: white;
        padding: 1.4rem 1.7rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
    }

    .lp-hero h1 {
        color: white;
        margin: 0;
        padding: 0;
        font-size: 2rem;
    }

    .lp-hero p {
        color: #E0E7FF;
        margin: 0.4rem 0 0;
    }

    </style>
    """, unsafe_allow_html=True)


def render_brand_header():

    html = (
        '<div class="lp-hero">'
        '<h1>🎓 LearnPilot AI</h1>'
        '<p>Your intelligent, adaptive learning companion '
        '| CS582 Artificial Intelligence</p>'
        '</div>'
    )

    st.markdown(html, unsafe_allow_html=True)
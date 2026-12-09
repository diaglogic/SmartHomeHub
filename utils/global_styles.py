import streamlit as st

def apply_mobile_styles():
    st.markdown("""
    <style>
    /* Mobile Responsiveness Overrides */
    @media (max-width: 768px) {
        /* Reduce excessive default Streamlit top/side padding */
        .block-container {
            padding-top: 1.25rem !important;
            padding-bottom: 1rem !important;
            padding-left: 0.6rem !important;
            padding-right: 0.6rem !important;
            max-width: 100% !important;
        }

        /* Scale down banner titles and headers so they don't wrap awkwardly */
        h1 {
            font-size: 1.45rem !important;
            line-height: 1.2 !important;
        }
        h2 {
            font-size: 1.2rem !important;
        }
        h3 {
            font-size: 1.05rem !important;
        }

        /* Keep 7-column calendar grids in 7 columns instead of stacking vertically */
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(7)) {
            display: grid !important;
            grid-template-columns: repeat(7, minmax(0, 1fr)) !important;
            gap: 2px !important;
        }
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(7)) > [data-testid="stColumn"] {
            width: 100% !important;
            min-width: 0 !important;
            padding: 0 !important;
        }

        /* Compact calendar buttons and day cells to fit 7 across a phone screen */
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(7)) button {
            padding: 2px 0 !important;
            font-size: 0.72rem !important;
            min-height: 30px !important;
            line-height: 1.1 !important;
        }
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(7)) p,
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(7)) div {
            font-size: 0.7rem !important;
            line-height: 1.15 !important;
            word-break: break-word !important;
        }

        /* Prevent horizontal scrollbars and make general buttons compact */
        [data-testid="stHorizontalBlock"] {
            gap: 0.4rem !important;
        }
        .stButton > button {
            padding: 0.35rem 0.55rem !important;
            font-size: 0.82rem !important;
            min-height: 34px !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

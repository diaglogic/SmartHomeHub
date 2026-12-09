import streamlit as st


def get_global_styles(dark_mode: bool = False, brightness: int = 100) -> str:
    bg_color = "#121212" if dark_mode else "#e6f2ff"
    text_color = "#f0f2f6" if dark_mode else "#111111"
    card_bg = "#1e1e1e" if dark_mode else "#ffffff"
    border_color = "#333333" if dark_mode else "#cccccc"

    return f"""
    <style>
    /* Global Theme & Brightness Control */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
        filter: brightness({brightness}%);
    }}

    [data-testid="stHeader"] {{
        background-color: transparent;
    }}

    /* Card & Container Styling */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {card_bg};
        border-color: {border_color};
        border-radius: 10px;
    }}

    /* Floating Top-Left Settings Gear */
    .st-key-display_bar {{
        position: fixed !important;
        top: 0.6rem !important;
        left: 0.75rem !important;
        z-index: 999999 !important;
        width: auto !important;
    }}
    .st-key-display_bar button {{
        border-radius: 999px !important;
        padding: 0.3rem 0.65rem !important;
        min-height: 36px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2) !important;
    }}
    </style>
    """


def apply_mobile_styles() -> None:
    st.markdown(
        """
        <style>
        /* Mobile Responsiveness Overrides */
        @media (max-width: 768px) {
            /* Reduce excessive default Streamlit top/side padding */
            .block-container {
                padding-top: 3rem !important;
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

            /* Compact Weather Header & Metrics on Mobile */
            .app-title-right {
                font-size: 1.35rem !important;
                text-align: center !important;
            }
            .moon-badge-2x {
                justify-content: center !important;
                font-size: 0.9rem !important;
            }
            [data-testid="stMetricValue"] {
                font-size: 1.35rem !important;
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
        """,
        unsafe_allow_html=True,
    )import streamlit as st


def get_global_styles(dark_mode: bool = False, brightness: int = 100) -> str:
    bg_color = "#121212" if dark_mode else "#e6f2ff"
    text_color = "#f0f2f6" if dark_mode else "#111111"
    card_bg = "#1e1e1e" if dark_mode else "#ffffff"
    border_color = "#333333" if dark_mode else "#cccccc"

    return f"""
    <style>
    /* Global Theme & Brightness Control */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
        filter: brightness({brightness}%);
    }}

    [data-testid="stHeader"] {{
        background-color: transparent;
    }}

    /* Card & Container Styling */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {card_bg};
        border-color: {border_color};
        border-radius: 10px;
    }}
    </style>
    """


def apply_mobile_styles() -> None:
    st.markdown(
        """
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
        """,
        unsafe_allow_html=True,
    )

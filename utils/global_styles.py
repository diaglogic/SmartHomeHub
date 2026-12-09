import streamlit as st


def get_global_styles(dark_mode: bool = False, brightness: int = 100) -> str:
    bg_color = "#121212" if dark_mode else "#e6f2ff"
    text_color = "#f0f2f6" if dark_mode else "#111111"
    card_bg = "#1e1e1e" if dark_mode else "#ffffff"
    border_color = "#333333" if dark_mode else "#cccccc"
    dock_bg = "rgba(24, 26, 31, 0.92)" if dark_mode else "rgba(255, 255, 255, 0.92)"
    pill_bg = "#262932" if dark_mode else "#f0f4f9"
    pill_border = "#3d4250" if dark_mode else "#c8d6e5"

    return f"""
    <style>
    /* Global Theme & Brightness Control */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
        filter: brightness({brightness}%);
    }}

    /* Keep Streamlit's top-right toolbar (Share, star, menu) visible & transparent */
    [data-testid="stHeader"] {{
        background-color: transparent !important;
        pointer-events: none;
    }}
    [data-testid="stHeader"] * {{
        pointer-events: auto;
    }}

    .block-container {{
        padding-top: 5.4rem !important;
    }}

    /* Card & Container Styling */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {card_bg};
        border-color: {border_color};
        border-radius: 14px;
    }}

    /* 1. Isolated Top-Left Floating Settings Gear */
    .st-key-display_bar {{
        position: fixed !important;
        top: 0.6rem !important;
        left: 0.75rem !important;
        z-index: 1000001 !important;
        width: auto !important;
    }}
    .st-key-display_bar button {{
        border-radius: 999px !important;
        min-height: 48px !important;
        padding: 0.4rem 0.85rem !important;
        font-size: 1.15rem !important;
        background: {dock_bg} !important;
        border: 1.5px solid {pill_border} !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22) !important;
    }}

    /* 2. Centered Bubbly GPS Nav Dock spanning between Gear (left) & Toolbar (right) */
    .st-key-gps_nav_dock {{
        position: fixed !important;
        top: 0.5rem !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: clamp(320px, calc(100vw - 340px), 1100px) !important;
        z-index: 1000000 !important;
        background: {dock_bg} !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid {pill_border} !important;
        border-radius: 26px !important;
        padding: 0.4rem 0.65rem !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22) !important;
    }}

    /* Automatically space any number of buttons evenly across the dock */
    .st-key-gps_nav_dock [data-testid="stHorizontalBlock"] {{
        display: grid !important;
        grid-auto-flow: column !important;
        grid-auto-columns: minmax(0, 1fr) !important;
        gap: 0.55rem !important;
        align-items: center !important;
    }}
    .st-key-gps_nav_dock [data-testid="stColumn"] {{
        width: 100% !important;
        min-width: 0 !important;
        padding: 0 !important;
    }}

    /* Chunky, Bubbly GPS Touch Buttons (~2x size) */
    .st-key-gps_nav_dock button {{
        border-radius: 20px !important;
        min-height: 52px !important;
        padding: 0.5rem 0.65rem !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.01em !important;
        border: 1.5px solid {pill_border} !important;
        background-color: {pill_bg} !important;
        color: {text_color} !important;
        box-shadow: 0 3px 0 rgba(0, 0, 0, 0.16) !important;
        transition: transform 0.12s ease, box-shadow 0.12s ease !important;
        white-space: nowrap !important;
    }}

    .st-key-gps_nav_dock button:active {{
        transform: translateY(2px) !important;
        box-shadow: 0 1px 0 rgba(0, 0, 0, 0.16) !important;
    }}

    /* Active GPS Route / Screen Highlight */
    .st-key-gps_nav_dock button[kind="primary"] {{
        background: linear-gradient(135deg, #2b7fff 0%, #1a5fd6 100%) !important;
        color: #ffffff !important;
        border-color: #5ca0ff !important;
        box-shadow: 0 4px 12px rgba(43, 127, 255, 0.42) !important;
    }}
    </style>
    """


def apply_mobile_styles() -> None:
    st.markdown(
        """
        <style>
        /* Mobile Responsiveness Overrides */
        @media (max-width: 768px) {
            /* Leave room below the gear + bubbly nav dock */
            .block-container {
                padding-top: 7.4rem !important;
                padding-bottom: 1rem !important;
                padding-left: 0.55rem !important;
                padding-right: 0.55rem !important;
                max-width: 100% !important;
            }

            /* Keep Gear isolated top-left on mobile */
            .st-key-display_bar {
                top: 0.45rem !important;
                left: 0.5rem !important;
            }
            .st-key-display_bar button {
                min-height: 40px !important;
                padding: 0.25rem 0.65rem !important;
                font-size: 1rem !important;
            }

            /* Full-width centered bubbly dock below the top bar so all 4 buttons stay large & readable */
            .st-key-gps_nav_dock {
                top: 3.35rem !important;
                left: 50% !important;
                transform: translateX(-50%) !important;
                width: 96vw !important;
                padding: 0.35rem 0.4rem !important;
                border-radius: 22px !important;
            }
            .st-key-gps_nav_dock [data-testid="stHorizontalBlock"] {
                gap: 0.3rem !important;
            }
            .st-key-gps_nav_dock button {
                min-height: 46px !important;
                padding: 0.3rem 0.2rem !important;
                font-size: 0.82rem !important;
                border-radius: 16px !important;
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
    )

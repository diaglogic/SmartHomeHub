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
        height: 0 !important;
        min-height: 0 !important;
        pointer-events: none;
    }}
    [data-testid="stHeader"] * {{
        pointer-events: auto;
    }}

    /* Eliminate invisible top flow gap from fixed dock wrappers & pull content snug */
    .block-container,
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stMainBlockContainer"] {{
        padding-top: 3.1rem !important;
    }}

    [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {{
        gap: 0.45rem !important;
    }}

    /* Collapse the empty document-flow slots left behind by the fixed gear & dock */
    [data-testid="stElementContainer"]:has(.st-key-display_bar),
    [data-testid="stElementContainer"]:has(.st-key-gps_nav_dock),
    [data-testid="stLayoutWrapper"]:has(.st-key-display_bar),
    [data-testid="stLayoutWrapper"]:has(.st-key-gps_nav_dock) {{
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: visible !important;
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
        top: 0.45rem !important;
        left: 0.75rem !important;
        z-index: 1000001 !important;
        width: auto !important;
    }}
    .st-key-display_bar button {{
        border-radius: 999px !important;
        min-height: 46px !important;
        padding: 0.35rem 0.85rem !important;
        font-size: 1.15rem !important;
        background: {dock_bg} !important;
        border: 1.5px solid {pill_border} !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22) !important;
    }}

    /* 2. Centered Bubbly GPS Nav Dock spanning between Gear (left) & Toolbar (right) */
    .st-key-gps_nav_dock {{
        position: fixed !important;
        top: 0.35rem !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: clamp(320px, calc(100vw - 340px), 1100px) !important;
        z-index: 1000000 !important;
        background: {dock_bg} !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid {pill_border} !important;
        border-radius: 26px !important;
        padding: 0.3rem 0.6rem !important;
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
        min-height: 48px !important;
        padding: 0.4rem 0.65rem !important;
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

    /* Clean 2-Line Event Card Styling inside Scheduled Tasks */
    .sched-card-clean {{
        display: flex;
        flex-direction: column;
        gap: 2px;
        line-height: 1.25;
        padding: 2px 0;
    }}
    .sched-meta-line {{
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
        align-items: center;
        font-size: 0.72rem;
        opacity: 0.85;
    }}
    .sched-task-line {{
        font-size: 0.88rem;
        font-weight: 600;
        word-break: break-word;
    }}
    </style>
    """


def apply_mobile_styles() -> None:
    st.markdown(
        """
        <style>
        /* Mobile Layout & Proportion Fixes (Phones <= 768px only) */
        @media (max-width: 768px) {
            .block-container,
            [data-testid="stAppViewBlockContainer"],
            [data-testid="stMainBlockContainer"] {
                padding-top: 4.85rem !important;
                padding-bottom: 1rem !important;
                padding-left: 0.5rem !important;
                padding-right: 0.5rem !important;
                max-width: 100% !important;
            }

            /* Keep Gear isolated top-left on mobile */
            .st-key-display_bar {
                top: 0.35rem !important;
                left: 0.5rem !important;
            }
            .st-key-display_bar button {
                min-height: 36px !important;
                padding: 0.2rem 0.6rem !important;
                font-size: 0.95rem !important;
            }

            /* Centered bubbly GPS dock below top bar */
            .st-key-gps_nav_dock {
                top: 2.75rem !important;
                left: 50% !important;
                transform: translateX(-50%) !important;
                width: 96vw !important;
                padding: 0.25rem 0.35rem !important;
                border-radius: 20px !important;
            }
            .st-key-gps_nav_dock [data-testid="stHorizontalBlock"] {
                gap: 0.25rem !important;
            }
            .st-key-gps_nav_dock button {
                min-height: 40px !important;
                padding: 0.2rem 0.15rem !important;
                font-size: 0.8rem !important;
                border-radius: 14px !important;
            }

            /* Scale down headings & spacing so pages don't stretch vertically */
            h1 { font-size: 1.35rem !important; line-height: 1.15 !important; }
            h2 { font-size: 1.15rem !important; margin-bottom: 0.3rem !important; }
            h3 { font-size: 1.0rem !important; margin-bottom: 0.25rem !important; }
            hr { margin: 0.6rem 0 !important; }

            /* Keep 2-column rows side-by-side (Kyle/Kait tasks, Weather metrics, etc.) */
            [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(2)):not(:has(> [data-testid="stColumn"]:nth-child(3))) {
                display: grid !important;
                grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
                gap: 0.45rem !important;
            }
            [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(2)):not(:has(> [data-testid="stColumn"]:nth-child(3))) > [data-testid="stColumn"] {
                width: 100% !important;
                min-width: 0 !important;
            }

            /* Keep Calendar (left, ~38%) and Upcoming Week Events (right, ~62%) side-by-side */
            [data-testid="stHorizontalBlock"]:has(.st-key-cal_grid) {
                display: grid !important;
                grid-template-columns: 1.05fr 1.65fr !important;
                gap: 0.4rem !important;
                align-items: start !important;
            }

            /* Shrink the Calendar section by ~20% on mobile */
            .st-key-cal_grid {
                transform: scale(0.82);
                transform-origin: top left;
                width: 121% !important;
                margin-bottom: -18% !important;
            }
            .st-key-cal_grid [data-testid="stHorizontalBlock"] {
                gap: 1px !important;
            }
            .st-key-cal_grid .cal-month-title {
                font-size: 0.78rem !important;
            }
            .st-key-cal_grid .cal-dow {
                font-size: 0.62rem !important;
            }
            .st-key-cal_grid button {
                padding: 1px 0 !important;
                font-size: 0.62rem !important;
                min-height: 22px !important;
                line-height: 1.0 !important;
            }
            .st-key-gcal_actions {
                margin-top: 0.25rem !important;
            }
            .st-key-gcal_actions button {
                font-size: 0.68rem !important;
                min-height: 26px !important;
                padding: 0.15rem 0.25rem !important;
            }

            /* Compact event rows next to calendar on mobile */
            .sched-item-row [data-testid="stHorizontalBlock"] {
                display: grid !important;
                grid-template-columns: 1fr 24px !important;
                gap: 2px !important;
                align-items: center !important;
            }
            .sched-meta-line {
                font-size: 0.64rem !important;
                gap: 3px !important;
            }
            .sched-task-line {
                font-size: 0.76rem !important;
                line-height: 1.2 !important;
            }
            .sched-item-row button {
                min-height: 22px !important;
                padding: 0 !important;
                font-size: 0.68rem !important;
            }

            /* Keep 5-Day Forecast row in 5 compact side-by-side cards */
            [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5)):not(:has(> [data-testid="stColumn"]:nth-child(6))) {
                display: grid !important;
                grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
                gap: 0.25rem !important;
            }
            [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5)):not(:has(> [data-testid="stColumn"]:nth-child(6))) > [data-testid="stColumn"] {
                width: 100% !important;
                min-width: 0 !important;
                padding: 0 !important;
            }
            .forecast-card {
                padding: 0.35rem 0.2rem !important;
                font-size: 0.7rem !important;
                line-height: 1.15 !important;
            }
            .forecast-day { font-size: 0.72rem !important; }
            .forecast-icon { font-size: 1.25rem !important; margin: 2px 0 !important; }
            .forecast-cond { font-size: 0.65rem !important; }
            .forecast-temps { font-size: 0.75rem !important; }
            .forecast-rain, .forecast-moon-divider { font-size: 0.62rem !important; }

            /* Keep 7-column calendar grid in 7 columns */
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

            /* Compact Weather Header, Metrics, and Astro/Sign Boxes */
            .app-title-right {
                font-size: 1.25rem !important;
                text-align: right !important;
            }
            .moon-badge-2x {
                font-size: 0.85rem !important;
                padding: 0.25rem 0.5rem !important;
            }
            .location-title { font-size: 1.15rem !important; }
            .location-cond { font-size: 0.85rem !important; }
            [data-testid="stMetric"] {
                padding: 0.35rem 0.45rem !important;
            }
            [data-testid="stMetricLabel"] { font-size: 0.78rem !important; }
            [data-testid="stMetricValue"] { font-size: 1.25rem !important; }
            [data-testid="stMetricDelta"] { font-size: 0.72rem !important; }

            /* Compact general buttons & inputs */
            .stButton > button {
                padding: 0.3rem 0.5rem !important;
                font-size: 0.8rem !important;
                min-height: 32px !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

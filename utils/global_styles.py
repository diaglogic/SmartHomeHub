import streamlit as st
import streamlit.components.v1 as components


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
    # Force mobile browsers to render at a wider virtual viewport (~1050px) zoomed out,
    # allowing pinch-to-zoom in/out naturally without oversized stacked widgets.
    components.html(
        """
        <script>
        (function() {
            try {
                const doc = window.parent.document;
                const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent)
                    || window.parent.innerWidth <= 820;
                if (isMobile) {
                    let meta = doc.querySelector('meta[name="viewport"]');
                    if (!meta) {
                        meta = doc.createElement('meta');
                        meta.name = 'viewport';
                        doc.head.appendChild(meta);
                    }
                    meta.setAttribute(
                        'content',
                        'width=1050, initial-scale=0.36, minimum-scale=0.25, maximum-scale=5.0, user-scalable=yes'
                    );
                }
            } catch (e) {}
        })();
        </script>
        """,
        height=0,
    )

    st.markdown(
        """
        <style>
        /* Compact sizing when viewed on narrow/scaled viewports */
        @media (max-width: 1100px) {
            .block-container {
                padding-top: 4.8rem !important;
                padding-bottom: 1rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
                max-width: 100% !important;
            }

            .st-key-gps_nav_dock {
                width: calc(100vw - 270px) !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

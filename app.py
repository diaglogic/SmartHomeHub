import json
import os
import streamlit as st
import streamlit.components.v1 as components
from utils.global_styles import get_global_styles, apply_mobile_styles

HUB_SETTINGS_FILE = os.path.join("data", "hub_settings.json")
LOGO_PATH = os.path.join("assets", "bulli_logo_full.png")


def load_hub_settings() -> dict:
    if os.path.exists(HUB_SETTINGS_FILE):
        try:
            with open(HUB_SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return {
                    "dark_mode": bool(data.get("dark_mode", False)),
                    "brightness": int(data.get("brightness", 100)),
                }
        except (json.JSONDecodeError, OSError, ValueError):
            pass
    return {"dark_mode": False, "brightness": 100}


def save_hub_settings(settings: dict) -> None:
    os.makedirs(os.path.dirname(HUB_SETTINGS_FILE), exist_ok=True)
    with open(HUB_SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


st.set_page_config(
    page_title="Bulli Home Smarthub",
    page_icon=LOGO_PATH if os.path.exists(LOGO_PATH) else "🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "hub_settings" not in st.session_state:
    st.session_state.hub_settings = load_hub_settings()

settings = st.session_state.hub_settings

todo_page = st.Page("views/1_ToDo.py", title="To-Do", icon="✅", default=True)
grocery_page = st.Page("views/2_Grocery.py", title="Grocery", icon="🛒")
weather_page = st.Page("views/3_Weather.py", title="Weather", icon="🌤️")
trading_page = st.Page("views/4_Trading.py", title="Futures", icon="📈")

pg = st.navigation(
    [todo_page, grocery_page, weather_page, trading_page],
    position="hidden",
)

# 1. Isolated Top-Left Floating Settings Gear
with st.container(key="display_bar"):
    with st.popover("⚙️"):
        btn_label = "☀️ Light Mode" if settings["dark_mode"] else "🌙 Dark Mode"
        if st.button(btn_label, key="hub_dark_mode_btn", use_container_width=True):
            settings["dark_mode"] = not settings["dark_mode"]
            save_hub_settings(settings)
            st.rerun()

        new_brightness = st.slider(
            "💡 Brightness",
            min_value=50,
            max_value=120,
            value=settings["brightness"],
            step=5,
            format="%d%%",
            key="hub_brightness_slider",
        )
        if new_brightness != settings["brightness"]:
            settings["brightness"] = new_brightness
            save_hub_settings(settings)
            st.rerun()

        st.session_state.page_settings_slot = st.container()

# 2. Brand Logo Header
if os.path.exists(LOGO_PATH):
    with st.container(key="bulli_brand_header"):
        _, logo_col, _ = st.columns([2, 1, 2])
        with logo_col:
            st.image(LOGO_PATH, use_container_width=True)

# 3. Centered Bubbly GPS Nav Dock spanning between Gear (left) & Toolbar (right)
with st.container(key="gps_nav_dock"):
    nav_pages = [
        (todo_page, "✅ To-Do", "nav_todo_btn"),
        (grocery_page, "🛒 Grocery", "nav_groc_btn"),
        (weather_page, "🌤️ Weather", "nav_weath_btn"),
        (trading_page, "📈 Futures", "nav_trade_btn"),
    ]
    nav_cols = st.columns(len(nav_pages), vertical_alignment="center")
    for col, (page_obj, label, btn_key) in zip(nav_cols, nav_pages):
        with col:
            if st.button(
                label,
                key=btn_key,
                type="primary" if pg == page_obj else "secondary",
                use_container_width=True,
            ):
                st.switch_page(page_obj)

st.markdown(
    get_global_styles(
        dark_mode=settings["dark_mode"],
        brightness=settings["brightness"],
    ),
    unsafe_allow_html=True,
)
apply_mobile_styles()

pg.run()

components.html(
    """
    <script>
    const setCleanTitle = () => {
        if (window.parent.document.title !== "Bulli Home Smarthub") {
            window.parent.document.title = "Bulli Home Smarthub";
        }
    };
    setCleanTitle();
    const titleEl = window.parent.document.querySelector("title");
    if (titleEl) {
        new MutationObserver(setCleanTitle).observe(titleEl, { childList: true });
    }
    </script>
    """,
    height=0,
)

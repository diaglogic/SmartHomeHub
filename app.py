import json
import os
import streamlit as st
from utils.global_styles import get_global_styles, apply_mobile_styles

HUB_SETTINGS_FILE = os.path.join("data", "hub_settings.json")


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
    page_title="Home Command Hub",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "hub_settings" not in st.session_state:
    st.session_state.hub_settings = load_hub_settings()

settings = st.session_state.hub_settings

todo_page = st.Page("views/1_ToDo.py",
                    title="To-Do & Calendar", icon="✅", default=True)
grocery_page = st.Page("views/2_Grocery.py", title="Grocery Notepad", icon="🛒")
weather_page = st.Page("views/3_Weather.py",
                       title="Trenton Weather", icon="🌤️")
trading_page = st.Page("views/4_Trading.py", title="Futures & News", icon="📈")

pg = st.navigation(
    [todo_page, grocery_page, weather_page, trading_page],
    position="top",
)

# Floating top-left Gear Menu (Light/Dark + Brightness + Page-Specific Settings)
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

st.markdown(
    get_global_styles(
        dark_mode=settings["dark_mode"],
        brightness=settings["brightness"],
    ),
    unsafe_allow_html=True,
)
apply_mobile_styles()

pg.run()import json
import os
import streamlit as st
from utils.global_styles import get_global_styles, apply_mobile_styles

HUB_SETTINGS_FILE = os.path.join("data", "hub_settings.json")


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
    page_title="Home Command Hub",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "hub_settings" not in st.session_state:
    st.session_state.hub_settings = load_hub_settings()

settings = st.session_state.hub_settings

todo_page = st.Page("views/1_ToDo.py",
                    title="To-Do & Calendar", icon="✅", default=True)
grocery_page = st.Page("views/2_Grocery.py", title="Grocery Notepad", icon="🛒")
weather_page = st.Page("views/3_Weather.py",
                       title="Trenton Weather", icon="🌤️")
trading_page = st.Page("views/4_Trading.py", title="Futures & News", icon="📈")

pg = st.navigation(
    [todo_page, grocery_page, weather_page, trading_page],
    position="top",
)

# Compact top-right Dark Mode button + Lightbulb Brightness Popover
with st.container(key="display_bar"):
    _, col_mode, col_bulb = st.columns(
        [5.3, 0.85, 0.45], vertical_alignment="center")
    with col_mode:
        btn_label = "☀️ Light" if settings["dark_mode"] else "🌙 Dark"
        if st.button(btn_label, key="hub_dark_mode_btn", use_container_width=True):
            settings["dark_mode"] = not settings["dark_mode"]
            save_hub_settings(settings)
            st.rerun()
    with col_bulb:
        with st.popover("💡", use_container_width=True):
            new_brightness = st.slider(
                "Screen Brightness",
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

st.markdown(
    get_global_styles(
        dark_mode=settings["dark_mode"],
        brightness=settings["brightness"],
    ),
    unsafe_allow_html=True,
)
apply_mobile_styles()

pg.run()

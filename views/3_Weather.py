from datetime import date
import json
import os
import streamlit as st

from utils.weather import get_current_weather, get_moon_forecast, get_moon_phase
from utils.weather_styles import WEATHER_STYLES

SETTINGS_FILE = os.path.join("data", "weather_settings.json")

SIGN_LANGUAGE_DECK = [
    ("🤟", "I Love You", "Thumb, index, and pinky extended; middle and ring fingers folded."),
    ("👍", "Good / Yes", "Closed fist with thumb extended upward (or nodding fist for Yes)."),
    ("👋", "Hello / Goodbye", "Open hand with fingers together waving gently side to side."),
    ("🙏", "Please / Thank You",
     "Flat palm moving in a circular motion on the chest; chin-to-outward for thanks."),
    ("👌", "Okay", "Index finger touching thumb with remaining fingers extended or relaxed."),
    ("✋", "Stop / Wait",
     "Flat palm held upright, brought down briskly against the opposite palm."),
    ("🫶", "Help", "Thumbs-up hand resting on a flat open palm, lifted upward together."),
]


def get_daily_sign() -> tuple[str, str, str]:
    day_index = date.today().timetuple().tm_yday % len(SIGN_LANGUAGE_DECK)
    return SIGN_LANGUAGE_DECK[day_index]


def load_settings() -> dict:
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"unit": "Fahrenheit (°F)", "default_city": "Trenton, GA"}


def save_settings(settings: dict) -> None:
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


@st.cache_data(ttl=900, show_spinner=False)
def cached_weather(city_query: str, fahrenheit: bool) -> dict | None:
    return get_current_weather(city_query, use_fahrenheit=fahrenheit)


def render_weather_gear_controls(settings: dict, unit_options: list[str], current_unit: str) -> None:
    st.divider()
    unit_choice = st.radio(
        "Temperature Units",
        unit_options,
        index=unit_options.index(current_unit),
        key="weather_unit_radio",
    )
    if unit_choice != current_unit:
        settings["unit"] = unit_choice
        save_settings(settings)
        st.rerun()

    if st.button("Clear Weather Cache", key="weather_clear_cache", use_container_width=True):
        cached_weather.clear()
        st.rerun()


def main():
    settings = load_settings()
    unit_options = ["Fahrenheit (°F)", "Celsius (°C)"]

    current_unit = settings.get("unit", "Fahrenheit (°F)")
    if current_unit not in unit_options:
        current_unit = "Fahrenheit (°F)"

    st.markdown(WEATHER_STYLES, unsafe_allow_html=True)

    # Inject Units & Cache controls into the global top-left floating gear popover
    gear_slot = st.session_state.get("page_settings_slot")
    if gear_slot is not None:
        with gear_slot:
            render_weather_gear_controls(settings, unit_options, current_unit)

    current_moon = get_moon_phase()
    hdr_left, hdr_mid = st.columns([1.4, 2.6], vertical_alignment="center")
    with hdr_left:
        st.markdown(
            f"""
            <div class="moon-badge-2x">
                <span class="moon-badge-2x-icon">{current_moon.get('icon', '🌙')}</span>
                <strong>{current_moon.get('name', '--')}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hdr_mid:
        st.markdown(
            '<div class="app-title-right">Trenton Weather</div>', unsafe_allow_html=True)

    use_fahrenheit = current_unit == "Fahrenheit (°F)"
    city = st.text_input(
        "City",
        value=settings.get("default_city", "Trenton, GA"),
        placeholder="Enter a city name (e.g., Trenton, GA or Chattanooga)...",
        key="weather_city_input",
    )

    query = city.strip()
    if not query:
        st.button("Get Weather", type="primary", key="weather_fetch_empty")
        st.warning("Please enter a city name.")
        return

    try:
        with st.spinner(f"Fetching weather for {query}..."):
            data = cached_weather(query, use_fahrenheit)

        if not data:
            st.button("Get Weather", type="primary", key="weather_fetch_none")
            st.warning(f"No matching location found for '{query}'.")
            return

        moon_forecast = data.get("moon_forecast") or get_moon_forecast(days=5)
        astro_events = data.get("astro_events", [])
        forecast_days = data.get("forecast", [])

        today_high = data.get("today_high")
        today_low = data.get("today_low")
        if (today_high is None or today_high == "--") and forecast_days:
            today_high = forecast_days[0].get("high", "--")
        if (today_low is None or today_low == "--") and forecast_days:
            today_low = forecast_days[0].get("low", "--")
        today_high = today_high if today_high is not None else "--"
        today_low = today_low if today_low is not None else "--"

        btn_col, gap_col, loc_col, right_pad = st.columns(
            [1.25, 0.35, 3.1, 1.3])
        with btn_col:
            st.markdown("<div style='padding-top: 8px;'>",
                        unsafe_allow_html=True)
            st.button("Get Weather", type="primary", key="weather_fetch_main")
            st.markdown("</div>", unsafe_allow_html=True)
        with loc_col:
            st.markdown(
                f"""
                <div class="location-center">
                    <div class="location-title">{data['icon']} {data['location']}</div>
                    <div class="location-cond">{data['condition']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        left_half, right_half = st.columns([1.2, 0.8])

        with left_half:
            temp_col, hum_col = st.columns(2)
            with temp_col:
                st.metric(
                    "Temperature",
                    f"{data['temp']}{data['temp_unit']}",
                    f"Feels like {data['feels_like']}{data['temp_unit']}",
                    delta_color="off",
                )
                st.metric(
                    "Today's High / Low",
                    f"{today_high}° / {today_low}°",
                    f"Rise {data.get('sunrise', '--')} · Set {data.get('sunset', '--')}",
                    delta_color="off",
                )
            with hum_col:
                st.metric("Humidity", f"{data['humidity']}%")
                st.metric("Wind", f"{data['wind']} {data['wind_unit']}")

        with right_half:
            chips = []
            for ev in astro_events:
                chips.append(
                    f'<div class="space-event-chip">'
                    f'<div class="space-event-icon">{ev["icon"]}</div>'
                    f'<div class="space-event-title" title="{ev["title"]}">{ev["title"]}</div>'
                    f'<div class="space-event-meta">{ev["date"]}<br><strong>{ev["when"]}</strong></div>'
                    f'</div>'
                )
            chips_html = "".join(
                chips) if chips else "<div class='space-event-meta'>No upcoming events listed.</div>"

            space_box_html = (
                '<div class="space-events-box" style="margin-bottom: 10px;">'
                '<div class="space-events-header">Upcoming Astrological Events</div>'
                f'<div class="space-events-track">{chips_html}</div>'
                '</div>'
            )
            st.markdown(space_box_html, unsafe_allow_html=True)

            sign_icon, sign_word, sign_meaning = get_daily_sign()
            sign_box_html = (
                '<div class="space-events-box">'
                '<div class="space-events-header">Learning Sign Language</div>'
                '<div class="sign-body">'
                f'<div class="sign-hand-icon">{sign_icon}</div>'
                '<div>'
                f'<div class="sign-word">{sign_word}</div>'
                f'<div class="sign-meaning">{sign_meaning}</div>'
                '</div>'
                '</div>'
                '</div>'
            )
            st.markdown(sign_box_html, unsafe_allow_html=True)

        st.divider()
        st.subheader("5-Day Forecast")

        if forecast_days:
            cols = st.columns(len(forecast_days))
            for idx, (col, day) in enumerate(zip(cols, forecast_days)):
                m_day = moon_forecast[idx] if idx < len(moon_forecast) else {}
                m_icon = m_day.get("icon", "")
                m_name = m_day.get("name", "")
                with col:
                    card_html = (
                        '<div class="forecast-card">'
                        f'<div class="forecast-day">{day["day"]}</div>'
                        f'<div class="forecast-icon">{day["icon"]}</div>'
                        f'<div class="forecast-cond">{day["condition"]}</div>'
                        f'<div class="forecast-temps">{day["high"]}° / {day["low"]}°</div>'
                        f'<div class="forecast-rain">💧 {day["precip_chance"]}%</div>'
                        '<div class="forecast-moon-divider">'
                        f'<span class="forecast-moon-icon">{m_icon}</span>'
                        f'<span>{m_name}</span>'
                        '</div>'
                        '</div>'
                    )
                    st.markdown(card_html, unsafe_allow_html=True)

    except Exception as exc:
        st.error(f"Error fetching weather: {exc}")


main()

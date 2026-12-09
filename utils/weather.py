from datetime import date, datetime, timedelta, timezone
import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_INFO = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    61: ("Slight rain", "🌦️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    71: ("Slight snow", "🌨️"),
    73: ("Moderate snow", "❄️"),
    75: ("Heavy snow", "❄️"),
    80: ("Rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌧️"),
    82: ("Violent rain showers", "⛈️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm w/ hail", "⛈️"),
    99: ("Heavy thunderstorm w/ hail", "⛈️"),
}

# Known new moon reference epoch: 2000-01-06 18:14 UTC
SYNODIC_MONTH = 29.53058867
NEW_MOON_REF = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)

# Annual astronomical events (month, day, title, icon)
ANNUAL_ASTRO_EVENTS = [
    (1, 3, "Quadrantids Meteor Shower Peak", "☄️"),
    (3, 20, "Vernal (Spring) Equinox", "🌱"),
    (4, 22, "Lyrids Meteor Shower Peak", "☄️"),
    (5, 6, "Eta Aquariids Meteor Shower Peak", "☄️"),
    (6, 21, "Summer Solstice", "☀️"),
    (7, 30, "Southern Delta Aquariids Peak", "☄️"),
    (8, 12, "Perseids Meteor Shower Peak", "☄️"),
    (9, 22, "Autumnal (Fall) Equinox", "🍂"),
    (10, 21, "Orionids Meteor Shower Peak", "☄️"),
    (11, 17, "Leonids Meteor Shower Peak", "☄️"),
    (12, 14, "Geminids Meteor Shower Peak", "☄️"),
    (12, 21, "Winter Solstice", "❄️"),
    (12, 22, "Ursids Meteor Shower Peak", "☄️"),
]


def get_moon_phase(dt: datetime | None = None) -> dict:
    now = dt or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    days_since = (now - NEW_MOON_REF).total_seconds() / 86400.0
    cycle_pos = (days_since % SYNODIC_MONTH) / SYNODIC_MONTH

    if cycle_pos < 0.03 or cycle_pos >= 0.97:
        name, icon = "New Moon", "🌑"
    elif cycle_pos < 0.22:
        name, icon = "Waxing Crescent", "🌒"
    elif cycle_pos < 0.28:
        name, icon = "First Quarter", "🌓"
    elif cycle_pos < 0.47:
        name, icon = "Waxing Gibbous", "🌔"
    elif cycle_pos < 0.53:
        name, icon = "Full Moon", "🌕"
    elif cycle_pos < 0.72:
        name, icon = "Waning Gibbous", "🌖"
    elif cycle_pos < 0.78:
        name, icon = "Last Quarter", "🌗"
    else:
        name, icon = "Waning Crescent", "🌘"

    return {
        "name": name,
        "icon": icon,
        "cycle_pos": cycle_pos,
    }


def get_moon_forecast(days: int = 5) -> list[dict]:
    now_utc = datetime.now(timezone.utc).replace(
        hour=12, minute=0, second=0, microsecond=0)
    today_date = date.today()
    items = []

    for offset in range(days):
        target_dt = now_utc + timedelta(days=offset)
        target_date = today_date + timedelta(days=offset)
        phase = get_moon_phase(target_dt)
        day_label = "Today" if offset == 0 else target_date.strftime(
            "%a %m/%d")
        items.append(
            {
                "day": day_label,
                "name": phase["name"],
                "icon": phase["icon"],
            }
        )
    return items


def get_upcoming_astro_events(today: date | None = None, limit: int = 5) -> list[dict]:
    ref_date = today or date.today()
    now_utc = datetime.now(timezone.utc)
    days_since = (now_utc - NEW_MOON_REF).total_seconds() / 86400.0
    current_cycle = days_since % SYNODIC_MONTH

    events: list[tuple[date, str, str]] = []

    lunar_targets = [
        (0.5 * SYNODIC_MONTH, "Full Moon", "🌕"),
        (SYNODIC_MONTH, "New Moon", "🌑"),
    ]
    for target_day, label, icon in lunar_targets:
        delta_days = target_day - current_cycle
        if delta_days <= 0.5:
            delta_days += SYNODIC_MONTH
        event_date = date.fromordinal(ref_date.toordinal() + round(delta_days))
        events.append((event_date, label, icon))

    for year in (ref_date.year, ref_date.year + 1):
        for month, day, title, icon in ANNUAL_ASTRO_EVENTS:
            ev_date = date(year, month, day)
            if ev_date >= ref_date:
                events.append((ev_date, title, icon))

    events.sort(key=lambda item: item[0])

    formatted = []
    for ev_date, title, icon in events[:limit]:
        days_away = (ev_date - ref_date).days
        if days_away == 0:
            when = "Today"
        elif days_away == 1:
            when = "Tomorrow"
        else:
            when = f"In {days_away} days"

        formatted.append(
            {
                "date": ev_date.strftime("%b %d, %Y"),
                "title": title,
                "icon": icon,
                "when": when,
            }
        )
    return formatted


def get_coordinates(city: str) -> dict | None:
    query = city.strip()
    if not query:
        return None

    response = requests.get(
        GEOCODE_URL,
        params={"name": query, "count": 5, "language": "en", "format": "json"},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        return None

    top = results[0]
    return {
        "name": top.get("name"),
        "region": top.get("admin1", ""),
        "country": top.get("country", ""),
        "latitude": top["latitude"],
        "longitude": top["longitude"],
    }


def _format_iso_time(iso_str: str | None) -> str:
    if not iso_str or "T" not in iso_str:
        return "--"
    dt = datetime.fromisoformat(iso_str)
    return dt.strftime("%I:%M %p").lstrip("0")


def get_current_weather(city: str, use_fahrenheit: bool = True) -> dict | None:
    loc = get_coordinates(city)
    if not loc:
        return None

    temp_unit = "fahrenheit" if use_fahrenheit else "celsius"
    wind_unit = "mph" if use_fahrenheit else "kmh"
    unit_symbol = "°F" if use_fahrenheit else "°C"

    response = requests.get(
        FORECAST_URL,
        params={
            "latitude": loc["latitude"],
            "longitude": loc["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset",
            "forecast_days": 5,
            "temperature_unit": temp_unit,
            "wind_speed_unit": wind_unit,
            "timezone": "auto",
        },
        timeout=10,
    )
    response.raise_for_status()
    payload = response.json()

    current = payload.get("current", {})
    code = current.get("weather_code")
    condition, icon = WEATHER_INFO.get(code, (f"Code {code}", "🌡️"))

    daily_raw = payload.get("daily", {})
    dates = daily_raw.get("time", [])
    codes = daily_raw.get("weather_code", [])
    highs = daily_raw.get("temperature_2m_max", [])
    lows = daily_raw.get("temperature_2m_min", [])
    precip_probs = daily_raw.get("precipitation_probability_max", [])
    sunrises = daily_raw.get("sunrise", [])
    sunsets = daily_raw.get("sunset", [])

    forecast = []
    for idx, date_str in enumerate(dates):
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        day_label = "Today" if idx == 0 else dt.strftime("%a %m/%d")
        d_code = codes[idx] if idx < len(codes) else None
        d_cond, d_icon = WEATHER_INFO.get(d_code, (f"Code {d_code}", "🌡️"))
        forecast.append(
            {
                "day": day_label,
                "icon": d_icon,
                "condition": d_cond,
                "high": round(highs[idx]) if idx < len(highs) and highs[idx] is not None else "--",
                "low": round(lows[idx]) if idx < len(lows) and lows[idx] is not None else "--",
                "precip_chance": precip_probs[idx] if idx < len(precip_probs) and precip_probs[idx] is not None else 0,
            }
        )

    today_high = forecast[0]["high"] if forecast else "--"
    today_low = forecast[0]["low"] if forecast else "--"
    today_sunrise = _format_iso_time(sunrises[0]) if sunrises else "--"
    today_sunset = _format_iso_time(sunsets[0]) if sunsets else "--"

    return {
        "location": f"{loc['name']}, {loc['region']}".strip(", "),
        "condition": condition,
        "icon": icon,
        "temp": current.get("temperature_2m"),
        "feels_like": current.get("apparent_temperature"),
        "today_high": today_high,
        "today_low": today_low,
        "humidity": current.get("relative_humidity_2m"),
        "wind": current.get("wind_speed_10m"),
        "sunrise": today_sunrise,
        "sunset": today_sunset,
        "temp_unit": unit_symbol,
        "wind_unit": wind_unit,
        "forecast": forecast,
        "moon": get_moon_phase(),
        "moon_forecast": get_moon_forecast(days=5),
        "astro_events": get_upcoming_astro_events(limit=5),
    }

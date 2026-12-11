import calendar as pycal
import datetime
import json
import os
import streamlit as st
import streamlit.components.v1 as components

from utils.calendar_sync import (
    CREDENTIALS_FILE,
    GOOGLE_LIBS_AVAILABLE,
    REPEAT_OPTIONS,
    TOKEN_FILE,
    create_google_calendar_event,
    delete_google_calendar_event,
    expand_local_entries,
    fetch_google_calendar_events,
    get_google_creds,
)
from utils.todo_store import get_catalog, load_data, parse_natural_task, save_data
from utils.todo_styles import LIVE_FILTER_JS, STYLES
from utils.weather import get_current_weather, get_moon_forecast
from utils.weather_styles import WEATHER_STYLES

WEATHER_SETTINGS_FILE = os.path.join("data", "weather_settings.json")

COMPACT_FORECAST_CSS = """
<style>
.st-key-todo_forecast_strip {
    margin-top: -0.35rem !important;
    margin-bottom: -0.45rem !important;
}
.st-key-todo_forecast_strip .forecast-card {
    padding: 0.22rem 0.3rem !important;
    line-height: 1.05 !important;
    min-height: 0 !important;
    border-radius: 8px !important;
}
.st-key-todo_forecast_strip .forecast-day {
    font-size: 0.72rem !important;
    margin-bottom: 1px !important;
}
.st-key-todo_forecast_strip .forecast-icon {
    font-size: 1.05rem !important;
    margin: 0 !important;
    line-height: 1.0 !important;
}
.st-key-todo_forecast_strip .forecast-cond {
    display: none !important;
}
.st-key-todo_forecast_strip .forecast-temps {
    font-size: 0.78rem !important;
    margin: 1px 0 !important;
}
.st-key-todo_forecast_strip .forecast-rain {
    font-size: 0.65rem !important;
    margin: 0 !important;
}
.st-key-todo_forecast_strip .forecast-moon-divider {
    margin-top: 2px !important;
    padding-top: 2px !important;
    font-size: 0.62rem !important;
}
.st-key-todo_forecast_strip .forecast-moon-divider span:last-child {
    display: none !important;
}
@media (max-width: 768px) {
    .st-key-todo_forecast_strip .forecast-card {
        padding: 0.18rem 0.1rem !important;
    }
    .st-key-todo_forecast_strip .forecast-day {
        font-size: 0.62rem !important;
    }
    .st-key-todo_forecast_strip .forecast-icon {
        font-size: 0.92rem !important;
    }
    .st-key-todo_forecast_strip .forecast-temps {
        font-size: 0.66rem !important;
    }
    .st-key-todo_forecast_strip .forecast-rain {
        font-size: 0.56rem !important;
    }
}
</style>
"""


def _load_weather_prefs() -> tuple[str, bool]:
    if os.path.exists(WEATHER_SETTINGS_FILE):
        try:
            with open(WEATHER_SETTINGS_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            city = cfg.get("default_city", "Trenton, GA")
            is_f = cfg.get("unit", "Fahrenheit (°F)") == "Fahrenheit (°F)"
            return city, is_f
        except Exception:
            pass
    return "Trenton, GA", True


@st.cache_data(ttl=900, show_spinner=False)
def _cached_todo_weather(city_query: str, fahrenheit: bool) -> dict | None:
    return get_current_weather(city_query, use_fahrenheit=fahrenheit)


def render_five_day_forecast():
    city, use_f = _load_weather_prefs()
    with st.expander(f"🌤️ 5-Day Forecast ({city})", expanded=True):
        try:
            w_data = _cached_todo_weather(city, use_f)
        except Exception as exc:
            st.warning(f"Could not load forecast: {exc}")
            return

        if not w_data:
            st.caption("Weather data unavailable.")
            return

        forecast_days = w_data.get("forecast", [])
        moon_forecast = w_data.get(
            "moon_forecast") or get_moon_forecast(days=5)

        if not forecast_days:
            st.caption("No forecast days available.")
            return

        with st.container(key="todo_forecast_strip"):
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


def clear_all_scheduled():
    st.session_state.todo_data["scheduled_tasks"] = []
    save_data(st.session_state.todo_data)


def clear_todo_list():
    st.session_state.todo_data["assigned_tasks"] = {"Kyle": [], "Kait": []}
    save_data(st.session_state.todo_data)


def handle_quick_assign_or_schedule():
    """
    Handles both:
    1) Checking items in the catalog and assigning to Kyle / Kait / Both.
    2) Typing a natural-language task like 'Painting this Saturday' -> auto-schedules
       on that date and syncs to Google Calendar when signed in.
    """
    person = st.session_state.get("assign_person") or "Kyle"
    raw_text = (st.session_state.get("task_name_input") or "").strip()
    data = st.session_state.todo_data
    catalog = get_catalog(data)
    changed = False

    # 1. Assign any checked catalog items
    targets = ["Kyle", "Kait"] if person == "Both" else [person]
    for cat, items in catalog.items():
        for item in items:
            chk_key = f"chk_{cat}_{item}"
            if st.session_state.get(chk_key, False):
                for p in targets:
                    t_list = data["assigned_tasks"].setdefault(p, [])
                    if item not in t_list:
                        t_list.append(item)
                st.session_state[chk_key] = False
                changed = True

    # 2. Process typed text (natural-language date -> calendar, otherwise -> immediate to-do)
    if raw_text:
        clean_title, parsed_date = parse_natural_task(raw_text)
        if parsed_date is not None:
            creds = get_google_creds(interactive=False)
            if creds is not None:
                try:
                    create_google_calendar_event(
                        parsed_date,
                        person,
                        clean_title,
                        "Does not repeat",
                    )
                    st.session_state.pop("gcal_events", None)
                except Exception:
                    data.setdefault("scheduled_tasks", []).append({
                        "date": parsed_date.isoformat(),
                        "who": person,
                        "repeat": "Does not repeat",
                        "task": clean_title,
                    })
                    changed = True
            else:
                data.setdefault("scheduled_tasks", []).append({
                    "date": parsed_date.isoformat(),
                    "who": person,
                    "repeat": "Does not repeat",
                    "task": clean_title,
                })
                changed = True
        else:
            for p in targets:
                t_list = data["assigned_tasks"].setdefault(p, [])
                if clean_title not in t_list:
                    t_list.append(clean_title)
            changed = True

        st.session_state["task_name_input"] = ""

    if changed:
        save_data(data)


def _format_short_date(date_iso: str, today: datetime.date) -> str:
    try:
        d_obj = datetime.date.fromisoformat(date_iso)
        if d_obj == today:
            return "Today"
        if d_obj == today + datetime.timedelta(days=1):
            return "Tomorrow"
        return d_obj.strftime("%a %m/%d")
    except ValueError:
        return date_iso


def render_scheduled_tasks(data):
    today = datetime.date.today()
    st.session_state.setdefault("cal_year", today.year)
    st.session_state.setdefault("cal_month", today.month)
    st.session_state.setdefault("selected_cal_date", None)

    cal_year = st.session_state.cal_year
    cal_month = st.session_state.cal_month
    creds = get_google_creds(interactive=False)
    is_signed_in = creds is not None

    end_bound = datetime.date(cal_year, cal_month, pycal.monthrange(
        cal_year, cal_month)[1]) + datetime.timedelta(days=31)
    local_entries = expand_local_entries(
        data.get("scheduled_tasks", []), end_bound)

    gcal_entries = []
    gcal_error = None
    if is_signed_in:
        cache_key = f"{cal_year}-{cal_month}"
        try:
            if st.session_state.get("gcal_cache_key") != cache_key or "gcal_events" not in st.session_state:
                st.session_state.gcal_events = fetch_google_calendar_events(
                    cal_year, cal_month)
                st.session_state.gcal_cache_key = cache_key
            gcal_entries = st.session_state.gcal_events
        except Exception as exc:
            gcal_error = str(exc)

    all_entries = sorted(
        local_entries + gcal_entries,
        key=lambda x: (x.get("date", ""), x.get("task", "").lower()),
    )
    event_dates = {e.get("date") for e in all_entries if e.get("date")}

    selected_date = st.session_state.selected_cal_date
    selected_iso = selected_date.isoformat() if selected_date else None
    today_iso = today.isoformat()
    week_end_iso = (today + datetime.timedelta(days=7)).isoformat()

    if selected_iso:
        visible_entries = [
            e for e in all_entries if e.get("date") == selected_iso]
    else:
        visible_entries = [
            e for e in all_entries
            if today_iso <= e.get("date", "") <= week_end_iso
        ]

    col_align = "top" if visible_entries else "bottom"

    with st.expander("📅 Upcoming Week & Calendar", expanded=True):
        cal_col, list_col = st.columns(
            [1.15, 2.85], gap="medium", vertical_alignment=col_align)

        with cal_col:
            with st.container(key="cal_grid"):
                nav_prev, nav_lbl, nav_today, nav_next = st.columns(
                    [0.55, 1.8, 0.9, 0.55], vertical_alignment="center")
                if nav_prev.button("◀", key="cal_prev_btn", use_container_width=True):
                    if cal_month == 1:
                        st.session_state.cal_year = cal_year - 1
                        st.session_state.cal_month = 12
                    else:
                        st.session_state.cal_month = cal_month - 1
                    st.rerun()
                nav_lbl.markdown(
                    f'<div class="cal-month-title">{pycal.month_abbr[cal_month]} {cal_year}</div>',
                    unsafe_allow_html=True,
                )
                if nav_today.button("Today", key="cal_today_btn", use_container_width=True):
                    st.session_state.cal_year = today.year
                    st.session_state.cal_month = today.month
                    st.session_state.selected_cal_date = None
                    st.rerun()
                if nav_next.button("▶", key="cal_next_btn", use_container_width=True):
                    if cal_month == 12:
                        st.session_state.cal_year = cal_year + 1
                        st.session_state.cal_month = 1
                    else:
                        st.session_state.cal_month = cal_month + 1
                    st.rerun()

                dow_cols = st.columns(7)
                for idx, dow in enumerate(["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]):
                    dow_cols[idx].markdown(
                        f'<div class="cal-dow">{dow}</div>', unsafe_allow_html=True)

                cal_matrix = pycal.Calendar(
                    firstweekday=6).monthdayscalendar(cal_year, cal_month)
                for w_idx, week in enumerate(cal_matrix):
                    w_cols = st.columns(7)
                    for d_idx, day_num in enumerate(week):
                        with w_cols[d_idx]:
                            if day_num == 0:
                                st.markdown("&nbsp;", unsafe_allow_html=True)
                            else:
                                d_obj = datetime.date(
                                    cal_year, cal_month, day_num)
                                d_iso = d_obj.isoformat()
                                has_ev = d_iso in event_dates
                                is_sel = d_iso == selected_iso
                                is_today = d_obj == today
                                label = f"{day_num}•" if has_ev else str(
                                    day_num)
                                btn_type = "primary" if (is_sel or (
                                    is_today and not selected_iso)) else "secondary"
                                if st.button(
                                    label,
                                    key=f"cal_d_{cal_year}_{cal_month}_{day_num}_{w_idx}",
                                    type=btn_type,
                                    use_container_width=True,
                                ):
                                    st.session_state.selected_cal_date = None if is_sel else d_obj
                                    st.rerun()

            with st.container(key="gcal_actions"):
                if not GOOGLE_LIBS_AVAILABLE:
                    st.caption("Install Google Calendar packages to sync.")
                elif is_signed_in:
                    b_ref, b_out = st.columns(2)
                    if b_ref.button("🔄 Sync", key="gcal_refresh_btn", use_container_width=True):
                        st.session_state.pop("gcal_events", None)
                        st.rerun()
                    if b_out.button("🚪 Sign out", key="gcal_signout_btn", use_container_width=True):
                        if os.path.exists(TOKEN_FILE):
                            os.remove(TOKEN_FILE)
                        st.session_state.pop("gcal_events", None)
                        st.rerun()
                elif not os.path.exists(CREDENTIALS_FILE):
                    st.caption(
                        "Add [google_token] in Streamlit Secrets or credentials.json locally to sign in.")
                else:
                    if st.button("🔑 Sign in with Google", key="gcal_signin_btn", use_container_width=True):
                        try:
                            get_google_creds(interactive=True)
                            st.session_state.pop("gcal_events", None)
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Google sign-in failed: {exc}")

        with list_col:
            if selected_iso:
                _, show_all_col, _ = st.columns([0.5, 2, 0.5])
                with show_all_col:
                    with st.container(key="gcal_show_all_wrap"):
                        if st.button(f"📅 {selected_iso} (This Week)", key="clear_date_filter_btn", use_container_width=True):
                            st.session_state.selected_cal_date = None
                            st.rerun()
            else:
                st.markdown(
                    '<div class="sched-meta-line" style="font-weight:700; margin-bottom:4px;">📌 Next 7 Days</div>',
                    unsafe_allow_html=True,
                )

            if gcal_error:
                st.warning(f"Google Calendar sync error: {gcal_error}")

            if not visible_entries:
                msg = (
                    f"No tasks on {selected_iso}."
                    if selected_iso
                    else "No events scheduled in the next 7 days."
                )
                st.markdown(
                    f'<div class="sched-empty-center">{msg}</div>', unsafe_allow_html=True)
            else:
                with st.container(key="sched_list_box"):
                    for idx, entry in enumerate(visible_entries):
                        st.markdown('<div class="sched-item-row">',
                                    unsafe_allow_html=True)
                        c_txt, c_del = st.columns(
                            [0.9, 0.1], vertical_alignment="center")
                        date_str = entry.get("date", "")
                        short_date = _format_short_date(date_str, today)
                        who_str = entry.get("who", "")
                        task_str = entry.get("task", "")
                        source = entry.get("source", "local")
                        repeat_lbl = entry.get("repeat", "Does not repeat")

                        if source == "gcal":
                            src_badge = '<span class="sched-badge-gcal">Google</span>'
                        elif repeat_lbl != "Does not repeat":
                            src_badge = f'<span class="sched-badge">{repeat_lbl}</span>'
                        else:
                            src_badge = ""

                        c_txt.markdown(
                            f'<div class="sched-card-clean">'
                            f'<div class="sched-meta-line">'
                            f'<span class="sched-badge">{short_date}</span>'
                            f'<span class="sched-badge">{who_str}</span>'
                            f'{src_badge}'
                            f'</div>'
                            f'<div class="sched-task-line">{task_str}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        del_key = f"del_sched_{source}_{idx}_{date_str}_{task_str}"
                        if c_del.button("✕", key=del_key, help="Remove scheduled task"):
                            if source == "gcal":
                                try:
                                    delete_google_calendar_event(
                                        entry.get("event_id"),
                                        entry.get("calendar_id", "primary"),
                                    )
                                    st.session_state.pop("gcal_events", None)
                                except Exception as exc:
                                    st.error(
                                        f"Could not delete Google Calendar event: {exc}")
                            else:
                                orig_list = data.get("scheduled_tasks", [])
                                raw_entry = entry.get("raw")
                                for orig_i, orig_entry in enumerate(orig_list):
                                    if orig_entry == raw_entry:
                                        orig_list.pop(orig_i)
                                        break
                                save_data(data)
                            st.rerun()
                        st.markdown("</div>", unsafe_allow_html=True)

            _, add_col, _ = st.columns(
                [0.5, 2, 0.5], vertical_alignment="center")
            with add_col:
                with st.popover("➕ Add Scheduled Task", use_container_width=True):
                    with st.form("add_scheduled_form", clear_on_submit=True):
                        default_d = selected_date if selected_date else today
                        task_date = st.date_input("Date", value=default_d)
                        who = st.selectbox("For", ["Both", "Kyle", "Kait"])
                        repeat_choice = st.selectbox("Repeat", REPEAT_OPTIONS)
                        task_desc = st.text_input(
                            "Task / Appointment", placeholder="e.g. Painting, Vet, Electric Bill")
                        sync_gcal = st.checkbox(
                            "Add to Google Calendar",
                            value=is_signed_in,
                            disabled=not is_signed_in,
                        )
                        b1, b2 = st.columns(2)
                        submitted = b1.form_submit_button(
                            "Save Scheduled Task", use_container_width=True)
                        b2.form_submit_button(
                            "Remove Local Tasks",
                            on_click=clear_all_scheduled,
                            use_container_width=True,
                        )
                        if submitted and task_desc.strip():
                            if is_signed_in and sync_gcal:
                                try:
                                    create_google_calendar_event(
                                        task_date,
                                        who,
                                        task_desc.strip(),
                                        repeat_choice,
                                    )
                                    st.session_state.pop("gcal_events", None)
                                except Exception as exc:
                                    st.error(
                                        f"Could not add to Google Calendar: {exc}")
                            else:
                                data.setdefault("scheduled_tasks", []).append(
                                    {
                                        "date": task_date.isoformat(),
                                        "who": who,
                                        "repeat": repeat_choice,
                                        "task": task_desc.strip(),
                                    }
                                )
                                save_data(data)
                            st.rerun()


def render_todo_box(data):
    assigned = data.get("assigned_tasks", {"Kyle": [], "Kait": []})
    kyle_tasks = assigned.get("Kyle", [])
    kait_tasks = assigned.get("Kait", [])
    rotating = data.get("rotating_tasks", [])

    with st.container(key="todo_box"):
        st.markdown(
            '<div class="todo-title">✅ Current To Do List</div>', unsafe_allow_html=True)

        # Shared Rotating Turn Bar (e.g. Feed the Dogs)
        if rotating:
            for r_idx, r_item in enumerate(rotating):
                c_pill, c_swap = st.columns(
                    [4.5, 1.1], gap="small", vertical_alignment="center")
                turn_who = r_item.get("current_turn", "Kyle")
                last_done = r_item.get("last_done", "")
                last_txt = f" · Last: {last_done}" if last_done else ""
                c_pill.markdown(
                    f'<div class="rotate-pill-card">'
                    f'<span class="rotate-task-name">🔄 {r_item.get("task", "Shared Chore")}</span>'
                    f'<span class="rotate-turn-badge">Up Next: {turn_who}{last_txt}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if c_swap.button("Done → Swap", key=f"rot_done_{r_idx}", use_container_width=True):
                    r_item["current_turn"] = "Kait" if turn_who == "Kyle" else "Kyle"
                    r_item["last_done"] = datetime.date.today().strftime("%m/%d")
                    save_data(data)
                    st.rerun()

        col_kyle, col_kait = st.columns(
            2, gap="large", vertical_alignment="top")

        with col_kyle:
            st.markdown(
                '<div class="todo-col-title">Kyle\'s Tasks</div>', unsafe_allow_html=True)
            if not kyle_tasks:
                st.caption("No tasks assigned.")
            else:
                for idx, task in enumerate(kyle_tasks):
                    c_txt, c_btn = st.columns(
                        [0.88, 0.12], vertical_alignment="center")
                    c_txt.markdown(
                        f'<div class="todo-line">• {task}</div>', unsafe_allow_html=True)
                    if c_btn.button("✓", key=f"done_Kyle_{idx}_{task}", help="Mark done"):
                        assigned["Kyle"].pop(idx)
                        save_data(data)
                        st.rerun()

        with col_kait:
            st.markdown(
                '<div class="todo-col-title">Kait\'s Tasks</div>', unsafe_allow_html=True)
            if not kait_tasks:
                st.caption("No tasks assigned.")
            else:
                for idx, task in enumerate(kait_tasks):
                    c_txt, c_btn = st.columns(
                        [0.88, 0.12], vertical_alignment="center")
                    c_txt.markdown(
                        f'<div class="todo-line">• {task}</div>', unsafe_allow_html=True)
                    if c_btn.button("✓", key=f"done_Kait_{idx}_{task}", help="Mark done"):
                        assigned["Kait"].pop(idx)
                        save_data(data)
                        st.rerun()

    _, c_clr, _ = st.columns([2.2, 1, 2.2])
    with c_clr:
        st.button("🗑️ Clear List", key="clear_todo_btn",
                  on_click=clear_todo_list, use_container_width=True)


def render_controls(data):
    catalog = get_catalog(data)
    c_search, c_input, c_who, c_go, c_manage = st.columns(
        [2.2, 2.4, 1.1, 1.1, 1.0], gap="small", vertical_alignment="center"
    )
    with c_search:
        st.text_input(
            "Search Tasks",
            key="search_query",
            placeholder="🔍 Filter tasks or calendar...",
            label_visibility="collapsed",
        )
    with c_input:
        st.text_input(
            "Task or Date Phrase",
            key="task_name_input",
            placeholder="➕ Task or 'Painting this Saturday'...",
            label_visibility="collapsed",
        )
    with c_who:
        st.selectbox(
            "Assign To",
            ["Kyle", "Kait", "Both"],
            index=0,
            key="assign_person",
            label_visibility="collapsed",
        )
    with c_go:
        st.button(
            "Add / Sched",
            key="schedule_task_btn",
            type="primary",
            on_click=handle_quick_assign_or_schedule,
            use_container_width=True,
        )
    with c_manage:
        with st.popover("⚙️ Manage", use_container_width=True):
            st.markdown("**Catalog & Rotating Chores**")
            with st.form("todo_manage_form", clear_on_submit=True, border=False):
                mode = st.radio(
                    "Action",
                    ["Add to Catalog", "Add Rotating Chore", "Remove from Catalog"],
                    horizontal=True,
                )
                sec_opts = list(catalog.keys()) + ["+ New Section"]
                sec_choice = st.selectbox("Section", options=sec_opts)
                new_sec = st.text_input(
                    "New Section Name (if creating)", placeholder="e.g., Garage")
                item_val = st.text_input(
                    "Task Name", placeholder="e.g., Feed the Dogs")
                if st.form_submit_button("Save", type="primary", use_container_width=True) and item_val.strip():
                    clean_item = item_val.strip()
                    if mode == "Add Rotating Chore":
                        rot_list = data.setdefault("rotating_tasks", [])
                        if all(r.get("task", "").lower() != clean_item.lower() for r in rot_list):
                            rot_list.append(
                                {"task": clean_item, "current_turn": "Kyle", "last_done": ""})
                    elif mode == "Add to Catalog":
                        cat_name = new_sec.strip() if sec_choice == "+ New Section" else sec_choice
                        if cat_name:
                            custom = data.setdefault(
                                "custom_tasks", {}).setdefault(cat_name, [])
                            if all(i.lower() != clean_item.lower() for i in custom):
                                custom.append(clean_item)
                            rem = data.get("removed_tasks", {}
                                           ).get(cat_name, [])
                            data.setdefault("removed_tasks", {})[cat_name] = [
                                r for r in rem if r.lower() != clean_item.lower()
                            ]
                    elif mode == "Remove from Catalog":
                        target_low = clean_item.lower()
                        for cat, items in catalog.items():
                            for itm in items:
                                if itm.lower() == target_low:
                                    if cat in data.get("custom_tasks", {}):
                                        data["custom_tasks"][cat] = [
                                            i for i in data["custom_tasks"][cat] if i.lower() != target_low
                                        ]
                                        if not data["custom_tasks"][cat]:
                                            del data["custom_tasks"][cat]
                                    rem_list = data.setdefault(
                                        "removed_tasks", {}).setdefault(cat, [])
                                    if all(r.lower() != target_low for r in rem_list):
                                        rem_list.append(itm)
                    save_data(data)
                    st.rerun()

            if data.get("rotating_tasks"):
                st.divider()
                st.caption("Active Rotating Chores:")
                for idx, r_itm in enumerate(data["rotating_tasks"]):
                    rc1, rc2 = st.columns([4, 1], vertical_alignment="center")
                    rc1.write(
                        f"🔄 {r_itm.get('task')} ({r_itm.get('current_turn')})")
                    if rc2.button("✕", key=f"del_rot_{idx}"):
                        data["rotating_tasks"].pop(idx)
                        save_data(data)
                        st.rerun()


def render_catalog(data):
    catalog = get_catalog(data)
    with st.container(key="catalog_box", height=280):
        if not catalog:
            st.info("No tasks in catalog. Add one via Manage!")
            return
        num_cols = min(4, len(catalog))
        cols = st.columns(num_cols, vertical_alignment="top")
        for idx, (category, items) in enumerate(catalog.items()):
            with cols[idx % num_cols]:
                st.markdown(
                    f'<div class="category-header">{category}</div>', unsafe_allow_html=True)
                for item in items:
                    st.checkbox(item, key=f"chk_{category}_{item}")


def main():
    st.markdown(STYLES, unsafe_allow_html=True)
    st.markdown(WEATHER_STYLES, unsafe_allow_html=True)
    st.markdown(COMPACT_FORECAST_CSS, unsafe_allow_html=True)
    st.session_state.todo_data = load_data()

    data = st.session_state.todo_data
    render_five_day_forecast()
    render_scheduled_tasks(data)
    render_todo_box(data)
    render_controls(data)
    render_catalog(data)
    components.html(LIVE_FILTER_JS, height=0)


main()

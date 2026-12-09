import calendar as pycal
import datetime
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
from utils.todo_store import get_catalog, load_data, save_data
from utils.todo_styles import LIVE_FILTER_JS, STYLES


def clear_all_scheduled():
    st.session_state.todo_data["scheduled_tasks"] = []
    save_data(st.session_state.todo_data)


def clear_todo_list():
    st.session_state.todo_data["assigned_tasks"] = {"Kyle": [], "Kait": []}
    save_data(st.session_state.todo_data)


def schedule_selected_tasks():
    person = st.session_state.get("assign_person")
    if person not in ("Kyle", "Kait"):
        return
    data = st.session_state.todo_data
    catalog = get_catalog(data)
    target_list = data["assigned_tasks"].setdefault(person, [])
    changed = False
    for cat, items in catalog.items():
        for item in items:
            chk_key = f"chk_{cat}_{item}"
            if st.session_state.get(chk_key, False):
                if item not in target_list:
                    target_list.append(item)
                st.session_state[chk_key] = False
                changed = True
    if changed:
        save_data(data)


def add_custom_task():
    new_task = (st.session_state.get("task_name_input") or "").strip()
    if not new_task:
        return
    data = st.session_state.todo_data
    cat = "General"
    custom = data.setdefault("custom_tasks", {}).setdefault(cat, [])
    if all(existing.lower() != new_task.lower() for existing in custom):
        custom.append(new_task)
    removed = data.get("removed_tasks", {}).get(cat, [])
    data.setdefault("removed_tasks", {})[cat] = [
        r for r in removed if r.lower() != new_task.lower()
    ]
    save_data(data)
    st.session_state["task_name_input"] = ""


def remove_catalog_task():
    target = (st.session_state.get("task_name_input") or "").strip()
    if not target:
        return
    data = st.session_state.todo_data
    catalog = get_catalog(data)
    target_lower = target.lower()
    changed = False
    for cat, items in catalog.items():
        for item in items:
            if item.lower() == target_lower:
                if cat in data.get("custom_tasks", {}):
                    data["custom_tasks"][cat] = [
                        i for i in data["custom_tasks"][cat] if i.lower() != target_lower
                    ]
                    if not data["custom_tasks"][cat]:
                        del data["custom_tasks"][cat]
                removed = data.setdefault(
                    "removed_tasks", {}).setdefault(cat, [])
                if all(r.lower() != target_lower for r in removed):
                    removed.append(item)
                st.session_state[f"chk_{cat}_{item}"] = False
                changed = True
    if changed:
        save_data(data)
    st.session_state["task_name_input"] = ""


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
                st.

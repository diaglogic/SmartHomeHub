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
        # Show only this upcoming week's events (today through +7 days)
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
                            "Task / Appointment", placeholder="e.g. Dentist, Vet, Electric Bill")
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

    with st.container(key="todo_box"):
        st.markdown(
            '<div class="todo-title">✅ Current To Do List</div>', unsafe_allow_html=True)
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
                    if c_btn.button("✕", key=f"done_Kyle_{idx}_{task}", help="Mark done"):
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
                    if c_btn.button("✕", key=f"done_Kait_{idx}_{task}", help="Mark done"):
                        assigned["Kait"].pop(idx)
                        save_data(data)
                        st.rerun()

    _, c_clr, _ = st.columns([2.2, 1, 2.2])
    with c_clr:
        st.button("🗑️ Clear List", key="clear_todo_btn",
                  on_click=clear_todo_list, use_container_width=True)


def render_controls():
    c_search, c_who, c_sched, c_input, c_rem, c_add = st.columns(
        [2.6, 1.3, 1.1, 1.6, 0.75, 0.65], vertical_alignment="bottom"
    )
    with c_search:
        st.text_input(
            "Search Tasks",
            key="search_query",
            placeholder="🔍 Filter tasks or scheduled items...",
            label_visibility="collapsed",
        )
    with c_who:
        st.selectbox(
            "Choose an option",
            ["Kyle", "Kait"],
            index=None,
            placeholder="Choose an option",
            key="assign_person",
            label_visibility="collapsed",
        )
    with c_sched:
        st.button(
            "Schedule Task",
            key="schedule_task_btn",
            on_click=schedule_selected_tasks,
            use_container_width=True,
        )
    with c_input:
        st.text_input(
            "Item name",
            key="task_name_input",
            placeholder="➕ Task name...",
            label_visibility="collapsed",
        )
    with c_rem:
        st.button(
            "Remove",
            key="remove_task_btn",
            on_click=remove_catalog_task,
            use_container_width=True,
        )import calendar as pycal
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
    if selected_iso:
        visible_entries = [
            e for e in all_entries if e.get("date") == selected_iso]
    else:
        visible_entries = [
            e for e in all_entries if e.get("date", "") >= today_iso]

    col_align = "top" if visible_entries else "bottom"

    with st.expander("📅 Upcoming Scheduled Tasks (Dentist, Vet, Bills, etc.)", expanded=True):
        cal_col, list_col = st.columns(
            [1.25, 2.75], gap="medium", vertical_alignment=col_align)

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
                _, show_all_col, _ = st.columns([1, 1.3, 1])
                with show_all_col:
                    with st.container(key="gcal_show_all_wrap"):
                        if st.button(f"📅 {selected_iso} (Show All)", key="clear_date_filter_btn", use_container_width=True):
                            st.session_state.selected_cal_date = None
                            st.rerun()

            if gcal_error:
                st.warning(f"Google Calendar sync error: {gcal_error}")

            if not visible_entries:
                msg = (
                    f"No scheduled tasks on {selected_iso}."
                    if selected_iso
                    else "No upcoming scheduled tasks yet. Click '➕ Add Scheduled Task' to add one."
                )
                st.markdown(
                    f'<div class="sched-empty-center">{msg}</div>', unsafe_allow_html=True)
            else:
                with st.container(key="sched_list_box"):
                    for idx, entry in enumerate(visible_entries):
                        st.markdown('<div class="sched-item-row">',
                                    unsafe_allow_html=True)
                        c_txt, c_del = st.columns(
                            [0.92, 0.08], vertical_alignment="center")
                        date_str = entry.get("date", "")
                        who_str = entry.get("who", "")
                        task_str = entry.get("task", "")
                        source = entry.get("source", "local")
                        cal_name = entry.get("calendar_name", "")
                        repeat_lbl = entry.get("repeat", "Does not repeat")

                        if source == "gcal":
                            src_label = f"Google: {cal_name}" if cal_name else "Google Cal"
                            gcal_tag = f'<span class="sched-badge-gcal">{src_label}</span>'
                        else:
                            gcal_tag = f'<span class="sched-badge">{repeat_lbl}</span>' if repeat_lbl != "Does not repeat" else ""

                        c_txt.markdown(
                            f'<div class="sched-row">{gcal_tag}<span class="sched-badge">{date_str}</span>'
                            f'<span class="sched-badge">{who_str}</span>{task_str}</div>',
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
                [1, 1.3, 1], vertical_alignment="center")
            with add_col:
                with st.popover("➕ Add Scheduled Task", use_container_width=True):
                    with st.form("add_scheduled_form", clear_on_submit=True):
                        default_d = selected_date if selected_date else today
                        task_date = st.date_input("Date", value=default_d)
                        who = st.selectbox("For", ["Both", "Kyle", "Kait"])
                        repeat_choice = st.selectbox("Repeat", REPEAT_OPTIONS)
                        task_desc = st.text_input(
                            "Task / Appointment", placeholder="e.g. Dentist, Vet, Electric Bill")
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

    with st.container(key="todo_box"):
        st.markdown(
            '<div class="todo-title">✅ Current To Do List</div>', unsafe_allow_html=True)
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
                    if c_btn.button("✕", key=f"done_Kyle_{idx}_{task}", help="Mark done"):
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
                    if c_btn.button("✕", key=f"done_Kait_{idx}_{task}", help="Mark done"):
                        assigned["Kait"].pop(idx)
                        save_data(data)
                        st.rerun()

    _, c_clr, _ = st.columns([2.2, 1, 2.2])
    with c_clr:
        st.button("🗑️ Clear List", key="clear_todo_btn",
                  on_click=clear_todo_list, use_container_width=True)


def render_controls():
    c_search, c_who, c_sched, c_input, c_rem, c_add = st.columns(
        [2.6, 1.3, 1.1, 1.6, 0.75, 0.65], vertical_alignment="bottom"
    )
    with c_search:
        st.text_input(
            "Search Tasks",
            key="search_query",
            placeholder="🔍 Filter tasks or scheduled items...",
            label_visibility="collapsed",
        )
    with c_who:
        st.selectbox(
            "Choose an option",
            ["Kyle", "Kait"],
            index=None,
            placeholder="Choose an option",
            key="assign_person",
            label_visibility="collapsed",
        )
    with c_sched:
        st.button(
            "Schedule Task",
            key="schedule_task_btn",
            on_click=schedule_selected_tasks,
            use_container_width=True,
        )
    with c_input:
        st.text_input(
            "Item name",
            key="task_name_input",
            placeholder="➕ Task name...",
            label_visibility="collapsed",
        )
    with c_rem:
        st.button(
            "Remove",
            key="remove_task_btn",
            on_click=remove_catalog_task,
            use_container_width=True,
        )
    with c_add:
        st.button(
            "Add",
            key="add_task_btn",
            on_click=add_custom_task,
            use_container_width=True,
        )


def render_catalog(data):
    catalog = get_catalog(data)
    with st.container(key="catalog_box", height=280):
        if not catalog:
            st.info("No tasks in catalog. Add one above!")
            return
        num_cols = min(6, len(catalog))
        cols = st.columns(num_cols, vertical_alignment="top")
        for idx, (category, items) in enumerate(catalog.items()):
            with cols[idx % num_cols]:
                st.markdown(
                    f'<div class="category-header">{category}</div>', unsafe_allow_html=True)
                for item in items:
                    st.checkbox(item, key=f"chk_{category}_{item}")


def main():
    st.markdown(STYLES, unsafe_allow_html=True)
    if "todo_data" not in st.session_state:
        st.session_state.todo_data = load_data()

    data = st.session_state.todo_data
    render_scheduled_tasks(data)
    render_todo_box(data)
    render_controls()
    render_catalog(data)
    components.html(LIVE_FILTER_JS, height=0)


main()

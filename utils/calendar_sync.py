import calendar as pycal
import datetime
import json
import os
import streamlit as st

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GOOGLE_LIBS_AVAILABLE = True
except ImportError:
    GOOGLE_LIBS_AVAILABLE = False

CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"
SCOPES = ["https://www.googleapis.com/auth/calendar"]

REPEAT_OPTIONS = ["Does not repeat", "Weekly",
                  "Bi-weekly", "Monthly", "Yearly"]
RRULE_MAP = {
    "Weekly": ["RRULE:FREQ=WEEKLY"],
    "Bi-weekly": ["RRULE:FREQ=WEEKLY;INTERVAL=2"],
    "Monthly": ["RRULE:FREQ=MONTHLY"],
    "Yearly": ["RRULE:FREQ=YEARLY"],
}


def _load_creds_from_secrets():
    try:
        if "google_token" in st.secrets:
            raw_token = st.secrets["google_token"]
            token_info = json.loads(raw_token) if isinstance(
                raw_token, str) else dict(raw_token)
            creds = Credentials.from_authorized_user_info(token_info, SCOPES)
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            return creds if creds and creds.valid else None
    except Exception:
        return None
    return None


def get_google_creds(interactive: bool = False):
    if not GOOGLE_LIBS_AVAILABLE:
        return None

    # 1. Check Streamlit Cloud Secrets first (used when hosted online)
    secret_creds = _load_creds_from_secrets()
    if secret_creds:
        return secret_creds

    # 2. Fall back to local token.json / credentials.json on desktop
    creds = None
    if os.path.exists(TOKEN_FILE):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        except Exception:
            creds = None

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            with open(TOKEN_FILE, "w", encoding="utf-8") as f:
                f.write(creds.to_json())
            return creds
        except Exception:
            creds = None

    if interactive and os.path.exists(CREDENTIALS_FILE):
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
        return creds

    return None


def get_calendar_service():
    creds = get_google_creds(interactive=False)
    if not creds:
        return None
    return build("calendar", "v3", credentials=creds)


def fetch_google_calendar_events(year: int, month: int) -> list[dict]:
    service = get_calendar_service()
    if not service:
        return []

    first_of_month = datetime.date(year, month, 1)
    start_bound = min(first_of_month, datetime.date.today())
    end_bound = datetime.date(year, month, pycal.monthrange(
        year, month)[1]) + datetime.timedelta(days=31)

    time_min = datetime.datetime.combine(
        start_bound, datetime.time.min).astimezone().isoformat()
    time_max = datetime.datetime.combine(
        end_bound, datetime.time.max).astimezone().isoformat()

    cal_list_resp = service.calendarList().list().execute()
    calendars = [
        c for c in cal_list_resp.get("items", [])
        if c.get("selected", True) or c.get("primary", False)
    ]
    if not calendars:
        calendars = [{"id": "primary", "primary": True}]

    events = []
    for cal in calendars:
        cal_id = cal["id"]
        cal_name = cal.get("summary", "")
        is_primary = cal.get("primary", False)
        try:
            result = (
                service.events()
                .list(
                    calendarId=cal_id,
                    timeMin=time_min,
                    timeMax=time_max,
                    maxResults=100,
                    singleEvents=True,
                    orderBy="startTime",
                )
                .execute()
            )
        except Exception:
            continue

        for ev in result.get("items", []):
            start = ev.get("start", {})
            if "dateTime" in start:
                raw_dt = start["dateTime"]
                date_str = raw_dt[:10]
                try:
                    parsed_dt = datetime.datetime.fromisoformat(raw_dt)
                    time_label = parsed_dt.strftime("%I:%M %p").lstrip("0")
                except ValueError:
                    time_label = ""
            else:
                date_str = start.get("date", "")
                time_label = "All Day"

            events.append(
                {
                    "source": "gcal",
                    "calendar_id": cal_id,
                    "calendar_name": "" if is_primary else cal_name,
                    "event_id": ev.get("id"),
                    "date": date_str,
                    "who": time_label or "Google Cal",
                    "task": ev.get("summary", "(No title)"),
                }
            )
    return events


def create_google_calendar_event(
    task_date: datetime.date,
    who: str,
    summary: str,
    repeat_choice: str = "Does not repeat",
) -> bool:
    service = get_calendar_service()
    if not service:
        return False
    title = f"[{who}] {summary}" if who and who != "Both" else summary
    end_date = task_date + datetime.timedelta(days=1)
    body = {
        "summary": title,
        "start": {"date": task_date.isoformat()},
        "end": {"date": end_date.isoformat()},
    }
    if repeat_choice in RRULE_MAP:
        body["recurrence"] = RRULE_MAP[repeat_choice]
    service.events().insert(calendarId="primary", body=body).execute()
    return True


def delete_google_calendar_event(event_id: str, calendar_id: str = "primary") -> bool:
    service = get_calendar_service()
    if not service or not event_id:
        return False
    service.events().delete(calendarId=calendar_id or "primary", eventId=event_id).execute()
    return True


def expand_local_entries(raw_tasks: list, end_bound: datetime.date) -> list[dict]:
    entries = []
    for e in raw_tasks:
        base_str = e.get("date", "")
        repeat_choice = e.get("repeat", "Does not repeat")
        try:
            cur = datetime.date.fromisoformat(base_str)
        except ValueError:
            continue

        if repeat_choice == "Does not repeat":
            entries.append(
                {
                    "source": "local",
                    "date": base_str,
                    "who": e.get("who", "Both"),
                    "task": e.get("task", ""),
                    "repeat": repeat_choice,
                    "raw": e,
                }
            )
            continue

        step_count = 0
        while cur <= end_bound and step_count < 60:
            entries.append(
                {
                    "source": "local",
                    "date": cur.isoformat(),
                    "who": e.get("who", "Both"),
                    "task": e.get("task", ""),
                    "repeat": repeat_choice,
                    "raw": e,
                }
            )
            step_count += 1
            if repeat_choice == "Weekly":
                cur += datetime.timedelta(days=7)
            elif repeat_choice == "Bi-weekly":
                cur += datetime.timedelta(days=14)
            elif repeat_choice == "Monthly":
                next_m = cur.month + 1
                next_y = cur.year + (1 if next_m > 12 else 0)
                next_m = 1 if next_m > 12 else next_m
                day = min(cur.day, pycal.monthrange(next_y, next_m)[1])
                cur = datetime.date(next_y, next_m, day)
            elif repeat_choice == "Yearly":
                next_y = cur.year + 1
                day = min(cur.day, pycal.monthrange(next_y, cur.month)[1])
                cur = datetime.date(next_y, cur.month, day)
            else:
                break
    return entries

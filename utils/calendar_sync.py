import calendar as pycal
import datetime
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

SCOPES = ["https://www.googleapis.com/auth/calendar"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"

REPEAT_OPTIONS = [
    "Does not repeat",
    "Daily",
    "Weekly",
    "Monthly",
    "Yearly",
]


def get_google_creds(interactive: bool = False):
    if not GOOGLE_LIBS_AVAILABLE:
        return None

    # 1. Deployed Streamlit Cloud: Load and refresh from [google_token] in Secrets
    if "google_token" in st.secrets:
        try:
            token_info = dict(st.secrets["google_token"])
            creds = Credentials.from_authorized_user_info(token_info, SCOPES)
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            if creds and creds.valid:
                return creds
        except Exception:
            pass

    # 2. Local Desktop: Load from token.json if available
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
            with open(TOKEN_FILE, "w", encoding="utf-8") as token_f:
                token_f.write(creds.to_json())
            return creds
        except Exception:
            creds = None

    # 3. Interactive local OAuth flow (only when running locally with credentials.json)
    if interactive and os.path.exists(CREDENTIALS_FILE):
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w", encoding="utf-8") as token_f:
            token_f.write(creds.to_json())
        return creds

    return None


def _get_service():
    creds = get_google_creds(interactive=False)
    if not creds:
        return None
    return build("calendar", "v3", credentials=creds)


def fetch_google_calendar_events(year: int, month: int) -> list[dict]:
    service = _get_service()
    if not service:
        return []

    start_dt = datetime.datetime(year, month, 1, 0, 0, 0) - datetime.timedelta(days=7)
    last_day = pycal.monthrange(year, month)[1]
    end_dt = datetime.datetime(year, month, last_day, 23, 59, 59) + datetime.timedelta(days=31)

    time_min = start_dt.isoformat() + "Z"
    time_max = end_dt.isoformat() + "Z"

    results = []
    cal_list = service.calendarList().list().execute().get("items", [])
    for cal in cal_list:
        cal_id = cal.get("id")
        cal_name = cal.get("summary", "")
        if not cal_id or cal.get("accessRole") == "freeBusyReader":
            continue
        try:
            events_resp = (
                service.events()
                .list(
                    calendarId=cal_id,
                    timeMin=time_min,
                    timeMax=time_max,
                    singleEvents=True,
                    orderBy="startTime",
                )
                .execute()
            )
        except Exception:
            continue

        for ev in events_resp.get("items", []):
            start_info = ev.get("start", {})
            raw_start = start_info.get("date") or start_info.get("dateTime", "")
            date_iso = raw_start[:10] if len(raw_start) >= 10 else ""
            if not date_iso:
                continue

            summary = ev.get("summary", "(No Title)")
            who = "Both"
            for person in ("Kyle", "Kait"):
                prefix = f"[{person}] "
                if summary.startswith(prefix):
                    who = person
                    summary = summary[len(prefix) :]
                    break

            results.append(
                {
                    "date": date_iso,
                    "who": who,
                    "task": summary,
                    "source": "gcal",
                    "event_id": ev.get("id"),
                    "calendar_id": cal_id,
                    "calendar_name": cal_name,
                    "repeat": "Google Cal",
                }
            )

    return results


def create_google_calendar_event(
    task_date: datetime.date,
    who: str,
    task_desc: str,
    repeat_choice: str = "Does not repeat",
) -> None:
    service = _get_service()
    if not service:
        raise RuntimeError("Not authenticated with Google Calendar.")

    summary = f"[{who}] {task_desc}" if who in ("Kyle", "Kait") else task_desc
    end_date = task_date + datetime.timedelta(days=1)

    event_body = {
        "summary": summary,
        "start": {"date": task_date.isoformat()},
        "end": {"date": end_date.isoformat()},
    }

    rrule_map = {
        "Daily": ["RRULE:FREQ=DAILY"],
        "Weekly": ["RRULE:FREQ=WEEKLY"],
        "Monthly": ["RRULE:FREQ=MONTHLY"],
        "Yearly": ["RRULE:FREQ=YEARLY"],
    }
    if repeat_choice in rrule_map:
        event_body["recurrence"] = rrule_map[repeat_choice]

    service.events().insert(calendarId="primary", body=event_body).execute()


def delete_google_calendar_event(event_id: str, calendar_id: str = "primary") -> None:
    service = _get_service()
    if not service:
        raise RuntimeError("Not authenticated with Google Calendar.")
    service.events().delete(calendarId=calendar_id, eventId=event_id).execute()


def expand_local_entries(scheduled_tasks: list[dict], end_bound: datetime.date) -> list[dict]:
    expanded = []
    for entry in scheduled_tasks:
        base_str = entry.get("date", "")
        try:
            curr_date = datetime.date.fromisoformat(base_str)
        except ValueError:
            continue

        repeat = entry.get("repeat", "Does not repeat")
        who = entry.get("who", "Both")
        task = entry.get("task", "")

        if repeat == "Does not repeat":
            expanded.append(
                {
                    "date": curr_date.isoformat(),
                    "who": who,
                    "task": task,
                    "repeat": repeat,
                    "source": "local",
                    "raw": entry,
                }
            )
            continue

        step_count = 0
        while curr_date <= end_bound and step_count < 366:
            expanded.append(
                {
                    "date": curr_date.isoformat(),
                    "who": who,
                    "task": task,
                    "repeat": repeat,
                    "source": "local",
                    "raw": entry,
                }
            )
            step_count += 1
            if repeat == "Daily":
                curr_date += datetime.timedelta(days=1)
            elif repeat == "Weekly":
                curr_date += datetime.timedelta(weeks=1)
            elif repeat == "Monthly":
                next_month = curr_date.month + 1
                next_year = curr_date.year + (next_month - 1) // 12
                next_month = ((next_month - 1) % 12) + 1
                max_day = pycal.monthrange(next_year, next_month)[1]
                curr_date = datetime.date(next_year, next_month, min(curr_date.day, max_day))
            elif repeat == "Yearly":
                next_year = curr_date.year + 1
                max_day = pycal.monthrange(next_year, curr_date.month)[1]
                curr_date = datetime.date(next_year, curr_date.month, min(curr_date.day, max_day))
            else:
                break

    return expanded

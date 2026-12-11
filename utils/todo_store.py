import datetime
import re
from utils.github_store import load_json_state, save_json_state

DATA_FILE = "data/todo_data.json"

DEFAULT_CATALOG = {
    "Cleaning": [
        "Clean Bathrooms",
        "Dust Furniture",
        "Mop Floors",
        "Vacuum Living Room",
        "Wipe Down Mirrors",
    ],
    "Kitchen": [
        "Clean Fridge",
        "Empty Dishwasher",
        "Load Dishwasher",
        "Take Out Recycling",
        "Take Out Trash",
        "Wipe Counters",
    ],
    "Laundry": [
        "Fold Laundry",
        "Put Away Clothes",
        "Wash Bedding",
        "Wash Dark Clothes",
        "Wash Towels",
    ],
    "Maintenance": [
        "Change HVAC Filter",
        "Check Smoke Detectors",
        "Replace Lightbulbs",
        "Tighten Loose Handles",
    ],
    "Outdoor & Yard": [
        "Mow Lawn",
        "Pull Weeds",
        "Sweep Porch",
        "Water Plants",
    ],
    "Pets & Errands": [
        "Brush Dogs",
        "Clean Dog Bowls",
        "Feed the Dogs",
        "Pick Up Yard",
        "Refill Pet Food",
        "Drop Off Mail",
    ],
}

DEFAULT_ROTATING_TASKS = [
    {
        "task": "Feed the Dogs",
        "current_turn": "Kyle",
        "last_done": "",
    }
]


def load_data() -> dict:
    loaded = load_json_state(DATA_FILE)
    if isinstance(loaded, dict):
        assigned = loaded.get("assigned_tasks", {})
        if not isinstance(assigned, dict):
            assigned = {}
        assigned.setdefault("Kyle", [])
        assigned.setdefault("Kait", [])
        rotating = loaded.get("rotating_tasks")
        if not isinstance(rotating, list):
            rotating = [dict(r) for r in DEFAULT_ROTATING_TASKS]
        return {
            "assigned_tasks": assigned,
            "scheduled_tasks": loaded.get("scheduled_tasks", []),
            "custom_tasks": loaded.get("custom_tasks", {}),
            "removed_tasks": loaded.get("removed_tasks", {}),
            "rotating_tasks": rotating,
        }
    return {
        "assigned_tasks": {"Kyle": [], "Kait": []},
        "scheduled_tasks": [],
        "custom_tasks": {},
        "removed_tasks": {},
        "rotating_tasks": [dict(r) for r in DEFAULT_ROTATING_TASKS],
    }


def save_data(data: dict) -> None:
    save_json_state(DATA_FILE, data)


def get_catalog(data: dict) -> dict:
    catalog = {}
    for cat, items in DEFAULT_CATALOG.items():
        catalog[cat] = list(items)

    for cat, items in data.get("custom_tasks", {}).items():
        if cat not in catalog:
            catalog[cat] = []
        for item in items:
            if item not in catalog[cat]:
                catalog[cat].append(item)

    for cat, removed in data.get("removed_tasks", {}).items():
        if cat in catalog:
            removed_lower = {r.lower() for r in removed}
            catalog[cat] = [i for i in catalog[cat]
                            if i.lower() not in removed_lower]
            if not catalog[cat]:
                del catalog[cat]

    sorted_catalog = {}
    for cat in sorted(catalog.keys(), key=str.lower):
        sorted_items = sorted(catalog[cat], key=str.lower)
        if sorted_items:
            sorted_catalog[cat] = sorted_items
    return sorted_catalog


_WEEKDAYS = {
    "monday": 0, "mon": 0,
    "tuesday": 1, "tue": 1, "tues": 1,
    "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3, "thur": 3, "thurs": 3,
    "friday": 4, "fri": 4,
    "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
}


def parse_natural_task(raw_text: str, base_date: datetime.date | None = None) -> tuple[str, datetime.date | None]:
    """
    Extracts natural-language dates like 'Painting this Saturday' or 'Vet tomorrow'
    and returns (clean_task_title, parsed_date_or_None).
    """
    text = (raw_text or "").strip()
    if not text:
        return "", None

    today = base_date or datetime.date.today()

    # 1. Explicit numeric date: MM/DD or MM/DD/YYYY or YYYY-MM-DD
    m_iso = re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", text)
    if m_iso:
        try:
            d = datetime.date(int(m_iso.group(1)), int(
                m_iso.group(2)), int(m_iso.group(3)))
            clean = re.sub(r"\s*(?:on\s+)?" + re.escape(m_iso.group(0)),
                           "", text, flags=re.I).strip(" -–,")
            return (clean or text), d
        except ValueError:
            pass

    m_md = re.search(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", text)
    if m_md:
        try:
            mon, day = int(m_md.group(1)), int(m_md.group(2))
            yr_str = m_md.group(3)
            yr = (2000 + int(yr_str)) if (yr_str and len(yr_str) ==
                                          2) else (int(yr_str) if yr_str else today.year)
            d = datetime.date(yr, mon, day)
            if not yr_str and d < today:
                d = datetime.date(today.year + 1, mon, day)
            clean = re.sub(r"\s*(?:on\s+)?" + re.escape(m_md.group(0)),
                           "", text, flags=re.I).strip(" -–,")
            return (clean or text), d
        except ValueError:
            pass

    # 2. Today / Tomorrow
    if re.search(r"\btoday\b", text, flags=re.I):
        clean = re.sub(r"\b(?:for\s+)?today\b", "",
                       text, flags=re.I).strip(" -–,")
        return (clean or text), today

    if re.search(r"\btomorrow\b", text, flags=re.I):
        clean = re.sub(r"\b(?:for\s+)?tomorrow\b", "",
                       text, flags=re.I).strip(" -–,")
        return (clean or text), today + datetime.timedelta(days=1)

    # 3. Weekday phrases: 'this Saturday', 'next Friday', 'on Tuesday', or standalone weekday
    m_wd = re.search(
        r"\b(?:(this|next|on)\s+)?(monday|mon|tuesday|tue|tues|wednesday|wed|thursday|thu|thur|thurs|friday|fri|saturday|sat|sunday|sun)\b",
        text,
        flags=re.I,
    )
    if m_wd:
        modifier = (m_wd.group(1) or "").lower()
        wd_name = m_wd.group(2).lower()
        target_wd = _WEEKDAYS[wd_name]
        days_ahead = (target_wd - today.weekday()) % 7
        if modifier == "next":
            days_ahead = days_ahead + 7 if days_ahead > 0 else 7
        d = today + datetime.timedelta(days=days_ahead)
        clean = (text[:m_wd.start()] + text[m_wd.end():]).strip(" -–,")
        clean = re.sub(r"\s{2,}", " ", clean)
        return (clean or text), d

    return text, None

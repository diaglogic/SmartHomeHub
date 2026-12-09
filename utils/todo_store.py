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
        "Brush Dog",
        "Clean Dog Bowls",
        "Pick Up Yard",
        "Refill Pet Food",
        "Drop Off Mail",
    ],
}


def load_data() -> dict:
    loaded = load_json_state(DATA_FILE)
    if isinstance(loaded, dict):
        assigned = loaded.get("assigned_tasks", {})
        if not isinstance(assigned, dict):
            assigned = {}
        assigned.setdefault("Kyle", [])
        assigned.setdefault("Kait", [])
        return {
            "assigned_tasks": assigned,
            "scheduled_tasks": loaded.get("scheduled_tasks", []),
            "custom_tasks": loaded.get("custom_tasks", {}),
            "removed_tasks": loaded.get("removed_tasks", {}),
        }
    return {
        "assigned_tasks": {"Kyle": [], "Kait": []},
        "scheduled_tasks": [],
        "custom_tasks": {},
        "removed_tasks": {},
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

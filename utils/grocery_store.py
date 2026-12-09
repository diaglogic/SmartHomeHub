import json
import os

DATA_FILE = os.path.join("data", "grocery_data.json")

DEFAULT_CATALOG = {
    "Produce": [
        "Apples", "Bananas", "Bell Peppers", "Broccoli", "Carrots",
        "Cilantro", "Garlic", "Lettuce", "Onions", "Potatoes",
        "Spinach", "Tomatoes"
    ],
    "Meat & Deli": [
        "Bacon", "Chicken Breast", "Chicken Thighs", "Deli Ham",
        "Deli Turkey", "Ground Beef", "Pork Chops", "Sausage"
    ],
    "Dairy & Eggs": [
        "Butter", "Cheddar Cheese", "Cream Cheese", "Eggs",
        "Heavy Cream", "Milk", "Mozzarella Cheese", "Sour Cream", "Yogurt"
    ],
    "Pantry & Dry Goods": [
        "All-Purpose Flour", "Black Beans", "Bread", "Cereal",
        "Chicken Broth", "Coffee", "Olive Oil", "Pasta",
        "Pasta Sauce", "Peanut Butter", "Rice", "Sugar", "Tortillas",
        "Worcestershire Sauce"
    ],
    "Frozen & Drinks": [
        "Frozen Pizza", "Frozen Vegetables", "Ice Cream",
        "Orange Juice", "Sparkling Water"
    ],
    "Household": [
        "Dish Soap", "Paper Towels", "Toilet Paper", "Trash Bags"
    ]
}


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {
            "selected_items": {},
            "dinners": [{"meal": "", "link": ""} for _ in range(5)]
        }
    data.setdefault("selected_items", {})
    data.setdefault("dinners", [{"meal": "", "link": ""} for _ in range(5)])
    data.setdefault("custom_items", {})
    data.setdefault("removed_items", {})
    return data


def save_data(data: dict) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def get_catalog(data: dict) -> dict:
    removed = data.get("removed_items", {})
    catalog = {}

    for cat, items in DEFAULT_CATALOG.items():
        rem_lower = {i.lower() for k, v in removed.items()
                     if k.lower() == cat.lower() for i in v}
        kept = [item for item in items if item.lower() not in rem_lower]
        if kept:
            catalog[cat] = kept

    for cat, items in data.get("custom_items", {}).items():
        matched_cat = next(
            (k for k in catalog if k.lower() == cat.lower()), cat)
        rem_lower = {i.lower() for k, v in removed.items()
                     if k.lower() == matched_cat.lower() for i in v}
        target = catalog.setdefault(matched_cat, [])
        existing_lower = {i.lower() for i in target}
        for item in items:
            if item.lower() not in existing_lower and item.lower() not in rem_lower:
                target.append(item)
                existing_lower.add(item.lower())
        if not target:
            catalog.pop(matched_cat, None)

    return {
        cat: sorted(items, key=str.lower)
        for cat, items in sorted(catalog.items(), key=lambda kv: kv[0].lower())
    }

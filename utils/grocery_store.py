import datetime
import json
import os
import re
from utils.github_store import load_json_state, save_json_state

DATA_FILE = "data/grocery_data.json"
RECEIPTS_DIR = os.path.join("data", "receipts")
RECEIPTS_LOG_FILE = os.path.join(RECEIPTS_DIR, "receipts_log.json")

STORES = [
    "🛒 Grocery",
    "🥩 Beef Shop",
    "🏪 Walmart",
    "🔨 Hardware",
]

STORE_ICONS = {
    "🛒 Grocery": "🛒",
    "🥩 Beef Shop": "🥩",
    "🏪 Walmart": "🏪",
    "🔨 Hardware": "🔨",
}

CATEGORY_ICONS = {
    "Produce": "🥬",
    "Meat & Beef Shop": "🥩",
    "Dairy & Eggs": "🥛",
    "Pantry & Spices": "🧂",
    "Bakery & Grains": "🍞",
    "Frozen & Drinks": "🧊",
    "Household & Pets": "🐾",
}

ITEM_ICON_KEYWORDS = [
    ("beef", "🥩"), ("steak", "🥩"), ("ribeye", "🥩"), ("roast", "🥩"),
    ("brisket", "🥩"), ("chuck", "🥩"), ("sirloin", "🥩"), ("ground beef", "🥩"),
    ("chicken", "🍗"), ("pork", "🥓"), ("bacon", "🥓"), ("sausage", "🌭"),
    ("ham", "🍖"), ("turkey", "🦃"), ("fish", "🐟"), ("salmon", "🐟"), ("shrimp", "🦐"),
    ("milk", "🥛"), ("cream", "🥛"), ("cheese", "🧀"), ("cheddar", "🧀"),
    ("mozzarella", "🧀"), ("butter", "🧈"), ("egg", "🥚"), ("yogurt", "🥣"),
    ("apple", "🍎"), ("banana", "🍌"), ("pepper", "🫑"), ("broccoli", "🥦"),
    ("carrot", "🥕"), ("garlic", "🧄"), ("lettuce", "🥬"), ("spinach", "🥬"),
    ("onion", "🧅"), ("potato", "🥔"), ("tomato", "🍅"), ("avocado", "🥑"),
    ("lemon", "🍋"), ("lime", "🍋"), ("berry", "🫐"), ("berries", "🫐"),
    ("bread", "🍞"), ("bagel", "🥯"), ("tortilla", "🫓"), ("bun", "🍔"),
    ("rice", "🍚"), ("pasta", "🍝"), ("flour", "🌾"), ("cereal", "🥣"),
    ("oats", "🥣"), ("salt", "🧂"), ("spice", "🧂"), ("seasoning", "🧂"),
    ("oil", "🫒"), ("sauce", "🫙"), ("broth", "🥫"), ("bean", "🥫"),
    ("coffee", "☕"), ("tea", "🫖"), ("sugar", "🍬"), ("honey", "🍯"),
    ("peanut butter", "🥜"), ("pizza", "🍕"), ("ice cream", "🍨"),
    ("juice", "🧃"), ("water", "💧"), ("soda", "🥤"),
    ("dog", "🐕"), ("pet", "🐾"), ("treat", "🦴"),
    ("paper towel", "🧻"), ("toilet paper", "🧻"), ("trash", "🗑️"),
    ("soap", "🧼"), ("detergent", "🧴"), ("foil", " алюминий"), ("bag", "🛍️"),
]

DEFAULT_CATALOG = {
    "Produce": [
        "Apples", "Avocados", "Bananas", "Bell Peppers", "Broccoli",
        "Carrots", "Celery", "Cilantro", "Garlic", "Jalapeños",
        "Lemons", "Lettuce", "Limes", "Mushrooms", "Onions",
        "Potatoes", "Spinach", "Sweet Potatoes", "Tomatoes"
    ],
    "Meat & Beef Shop": [
        "Bacon", "Beef Chuck Roast", "Beef Short Ribs", "Brisket",
        "Chicken Breast", "Chicken Thighs", "Chicken Wings",
        "Deli Ham", "Deli Turkey", "Filet Mignon", "Ground Beef",
        "Ground Pork", "NY Strip Steak", "Pork Chops", "Ribeye Steak",
        "Sausage", "Sirloin Steak"
    ],
    "Dairy & Eggs": [
        "Butter", "Cheddar Cheese", "Cottage Cheese", "Cream Cheese",
        "Eggs", "Heavy Cream", "Milk", "Mozzarella Cheese",
        "Parmesan Cheese", "Shredded Mexican Cheese", "Sour Cream", "Yogurt"
    ],
    "Pantry & Spices": [
        "All-Purpose Flour", "Apple Cider Vinegar", "Baking Powder",
        "Baking Soda", "BBQ Sauce", "Black Beans", "Black Pepper",
        "Brown Sugar", "Canned Diced Tomatoes", "Canned Corn",
        "Chicken Broth", "Beef Broth", "Coffee", "Cornstarch",
        "Garlic Powder", "Honey", "Hot Sauce", "Ketchup", "Kosher Salt",
        "Mayonnaise", "Mustard", "Olive Oil", "Onion Powder", "Paprika",
        "Pasta", "Pasta Sauce", "Peanut Butter", "Red Pepper Flakes",
        "Sea Salt", "Soy Sauce", "Sugar", "Table Salt", "Vegetable Oil",
        "Worcestershire Sauce"
    ],
    "Bakery & Grains": [
        "Bagels", "Bread", "Burger Buns", "English Muffins",
        "Hot Dog Buns", "Oats", "Rice", "Tortillas"
    ],
    "Frozen & Drinks": [
        "Frozen Berries", "Frozen Broccoli", "Frozen Pizza",
        "Frozen Vegetables", "Ice Cream", "Orange Juice",
        "Sparkling Water", "Sports Drinks"
    ],
    "Household & Pets": [
        "Aluminum Foil", "Dish Soap", "Dishwasher Pods", "Dog Food",
        "Dog Treats", "Laundry Detergent", "Paper Towels",
        "Parchment Paper", "Plastic Wrap", "Sponges", "Toilet Paper",
        "Trash Bags", "Ziploc Bags"
    ]
}

DEFAULT_ITEM_STORES = {
    "Beef Chuck Roast": "🥩 Beef Shop",
    "Beef Short Ribs": "🥩 Beef Shop",
    "Brisket": "🥩 Beef Shop",
    "Filet Mignon": "🥩 Beef Shop",
    "Ground Beef": "🥩 Beef Shop",
    "NY Strip Steak": "🥩 Beef Shop",
    "Ribeye Steak": "🥩 Beef Shop",
    "Sirloin Steak": "🥩 Beef Shop",
    "Aluminum Foil": "🏪 Walmart",
    "Dish Soap": "🏪 Walmart",
    "Dishwasher Pods": "🏪 Walmart",
    "Dog Food": "🏪 Walmart",
    "Dog Treats": "🏪 Walmart",
    "Laundry Detergent": "🏪 Walmart",
    "Paper Towels": "🏪 Walmart",
    "Toilet Paper": "🏪 Walmart",
    "Trash Bags": "🏪 Walmart",
    "Ziploc Bags": "🏪 Walmart",
}


def get_item_icon(item: str, category: str = "", custom_icons: dict | None = None) -> str:
    if custom_icons:
        for k, v in custom_icons.items():
            if k.lower() == item.lower() and v:
                return v
    low = item.lower()
    for kw, icon in ITEM_ICON_KEYWORDS:
        if kw in low:
            return icon if icon != " алюминий" else "🧻"
    return CATEGORY_ICONS.get(category, "🛍️")


def get_item_store(item: str, item_stores: dict | None = None) -> str:
    if item_stores:
        for k, v in item_stores.items():
            if k.lower() == item.lower() and v:
                return v
    for k, v in DEFAULT_ITEM_STORES.items():
        if k.lower() == item.lower():
            return v
    return "🛒 Grocery"


def load_data() -> dict:
    loaded = load_json_state(DATA_FILE)
    if isinstance(loaded, dict):
        data = loaded
    else:
        data = {
            "selected_items": {},
            "dinners": [{"meal": "", "link": ""} for _ in range(5)],
        }
    data.setdefault("selected_items", {})
    data.setdefault("dinners", [{"meal": "", "link": ""} for _ in range(5)])
    data.setdefault("custom_items", {})
    data.setdefault("removed_items", {})
    data.setdefault("item_stores", {})
    data.setdefault("item_icons", {})
    return data


def save_data(data: dict) -> None:
    save_json_state(DATA_FILE, data)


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


def save_receipt_photo(uploaded_file, store_name: str, trip_date: datetime.date, total_amount: float = 0.0, notes: str = "") -> str:
    os.makedirs(RECEIPTS_DIR, exist_ok=True)
    clean_store = re.sub(r"[^A-Za-z0-9_-]+", "_",
                         store_name).strip("_") or "Store"
    ext = os.path.splitext(uploaded_file.name)[1].lower() or ".jpg"
    if ext not in (".jpg", ".jpeg", ".png", ".webp"):
        ext = ".jpg"
    ts = datetime.datetime.now().strftime("%H%M%S")
    filename = f"{trip_date.isoformat()}_{clean_store}_{ts}{ext}"
    filepath = os.path.join(RECEIPTS_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(uploaded_file.getbuffer())

    log_entries = []
    if os.path.exists(RECEIPTS_LOG_FILE):
        try:
            with open(RECEIPTS_LOG_FILE, "r", encoding="utf-8") as f:
                log_entries = json.load(f)
        except Exception:
            log_entries = []

    log_entries.append({
        "date": trip_date.isoformat(),
        "store": store_name,
        "total": round(float(total_amount), 2),
        "notes": notes.strip(),
        "file": filepath.replace("\\", "/"),
        "processed": False,
    })

    with open(RECEIPTS_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log_entries, f, indent=2)

    return filepath

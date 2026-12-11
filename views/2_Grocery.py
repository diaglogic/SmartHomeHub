import datetime
import streamlit as st
import streamlit.components.v1 as components

from utils.grocery_store import (
    CATEGORY_ICONS,
    DEFAULT_CATALOG,
    STORE_ICONS,
    STORES,
    get_catalog,
    get_item_icon,
    get_item_store,
    load_data,
    save_data,
    save_receipt_photo,
)
from utils.grocery_styles import LIVE_FILTER_JS, STYLES


def clear_all_dinners(data):
    data["dinners"] = [{"meal": "", "link": ""} for _ in range(5)]
    for i in range(5):
        st.session_state[f"groc_meal_{i}"] = ""
        st.session_state[f"groc_link_{i}"] = ""
    save_data(data)


def _sync_item_widgets(item: str, is_checked: bool, qty: int = 1):
    """Keep all duplicate checkboxes/qty inputs across sections in sync."""
    prefix_chk = "groc_chk_"
    prefix_qty = "groc_qty_"
    suffix = f"_{item}"
    for key in list(st.session_state.keys()):
        if key.startswith(prefix_chk) and key.endswith(suffix):
            st.session_state[key] = is_checked
        elif key.startswith(prefix_qty) and key.endswith(suffix):
            if is_checked:
                st.session_state[key] = qty
            else:
                st.session_state.pop(key, None)


def _on_toggle_item(category: str, item: str):
    data = st.session_state.grocery_data
    selected = data["selected_items"]
    chk_key = f"groc_chk_{category}_{item}"
    checked = bool(st.session_state.get(chk_key, False))

    st.session_state[f"groc_open_cat_{category}"] = True

    if checked:
        qty = selected.get(item, 1)
        selected[item] = qty
        _sync_item_widgets(item, True, qty)
    else:
        selected.pop(item, None)
        _sync_item_widgets(item, False)

    save_data(data)


def _on_qty_change(category: str, item: str):
    data = st.session_state.grocery_data
    selected = data["selected_items"]
    qty_key = f"groc_qty_{category}_{item}"
    new_qty = int(st.session_state.get(qty_key, 1))

    st.session_state[f"groc_open_cat_{category}"] = True
    selected[item] = new_qty
    _sync_item_widgets(item, True, new_qty)
    save_data(data)


def render_top_toolbar(data):
    c_store, c_shop, c_rec = st.columns(
        [3.2, 1.05, 1.05], vertical_alignment="center")
    with c_store:
        store_options = ["All Stores"] + STORES
        selected_store = st.segmented_control(
            "Filter by Store",
            options=store_options,
            default="All Stores",
            key="groc_store_filter",
            label_visibility="collapsed",
        )
    with c_shop:
        shop_mode = st.toggle(
            "🛒 Shop Mode",
            value=False,
            key="groc_shop_mode",
            help="Hide catalog & dinners for clean in-store tapping",
        )
    with c_rec:
        with st.popover("📸 Receipt", use_container_width=True):
            st.caption("Save receipt photo for price tracking")
            rec_store = st.selectbox(
                "Store", options=STORES, key="groc_rec_store")
            rec_date = st.date_input(
                "Trip Date", value=datetime.date.today(), key="groc_rec_date")
            rec_total = st.number_input(
                "Receipt Total ($)", min_value=0.0, step=0.01, format="%.2f", key="groc_rec_total")
            rec_notes = st.text_input(
                "Notes (optional)", placeholder="e.g., Ribeyes + weekly staples", key="groc_rec_notes")
            rec_photo = st.file_uploader(
                "Take or upload receipt photo",
                type=["jpg", "jpeg", "png", "webp"],
                key="groc_rec_file",
            )
            if st.button("Save Receipt", type="primary", use_container_width=True, key="groc_rec_save_btn"):
                if rec_photo is not None:
                    saved_path = save_receipt_photo(
                        rec_photo, rec_store, rec_date, rec_total, rec_notes)
                    st.success(f"Saved: {saved_path}")
                else:
                    st.warning("Attach or snap a receipt photo first.")
    return selected_store or "All Stores", shop_mode


def render_notepad(data, active_store: str):
    selected = data["selected_items"]
    catalog = get_catalog(data)
    item_stores = data.get("item_stores", {})
    item_icons = data.get("item_icons", {})

    filtered_selected = {}
    for item, qty in selected.items():
        st_name = get_item_store(item, item_stores)
        if active_store == "All Stores" or st_name == active_store:
            filtered_selected[item] = qty

    header_label = "📝 Current Grocery Needs" if active_store == "All Stores" else f"📝 {active_store} List"

    with st.container(key="notepad_box", border=True):
        st.markdown(
            f'<div class="notepad-header-row">'
            f'<div class="notepad-title">{header_label}</div>'
            f'<div class="notepad-count-pill">{len(filtered_selected)} item{"s" if len(filtered_selected) != 1 else ""}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if not filtered_selected:
            empty_msg = (
                "Your list is empty. Expand a section below or tap ➕ Add / Edit Item."
                if active_store == "All Stores"
                else f"No items queued for {active_store}."
            )
            st.markdown(
                f'<div style="color: #d8e8df; font-size: 0.92rem; padding: 4px 0;">{empty_msg}</div>',
                unsafe_allow_html=True,
            )
        else:
            grouped = {}
            matched_items = set()
            for category, cat_items in catalog.items():
                cat_selected = [
                    (item, filtered_selected[item])
                    for item in cat_items
                    if item in filtered_selected and item not in matched_items
                ]
                if cat_selected:
                    grouped[category] = cat_selected
                    matched_items.update(item for item, _ in cat_selected)

            other_selected = [(item, qty) for item, qty in filtered_selected.items(
            ) if item not in matched_items]
            if other_selected:
                grouped["Other"] = other_selected

            for category, cat_selected in grouped.items():
                cat_icon = CATEGORY_ICONS.get(category, "📦")
                note_open_key = f"groc_open_note_{category}"
                st.session_state.setdefault(note_open_key, False)

                with st.expander(f"{cat_icon} {category}", expanded=st.session_state[note_open_key]):
                    cols_per_row = 3
                    for i in range(0, len(cat_selected), cols_per_row):
                        row_items = cat_selected[i: i + cols_per_row]
                        row_cols = st.columns(
                            cols_per_row, gap="small", vertical_alignment="center")
                        for col, (item, qty) in zip(row_cols, row_items):
                            with col:
                                icon = get_item_icon(
                                    item, category, item_icons)
                                store_tag = get_item_store(item, item_stores)
                                store_short = STORE_ICONS.get(store_tag, "🛒")
                                store_badge = f'<span class="shop-tile-store">{store_short}</span>' if active_store == "All Stores" else ""
                                c_card, c_done = st.columns(
                                    [5.2, 1], gap="small", vertical_alignment="center")
                                c_card.markdown(
                                    f'<div class="shop-tile-card">'
                                    f'<div class="shop-tile-left">'
                                    f'<span class="shop-tile-icon">{icon}</span>'
                                    f'<span class="shop-tile-name">{item}</span>'
                                    f'</div>'
                                    f'<div class="shop-tile-meta">{store_badge}<span class="shop-tile-qty">×{qty}</span></div>'
                                    f'</div>',
                                    unsafe_allow_html=True,
                                )
                                if c_done.button("✓", key=f"groc_del_{category}_{item}", help=f"Check off {item}"):
                                    st.session_state[note_open_key] = True
                                    data["selected_items"].pop(item, None)
                                    _sync_item_widgets(item, False)
                                    save_data(data)
                                    st.rerun()

    if filtered_selected:
        _, col_clear, _ = st.columns([2, 1.2, 2])
        with col_clear:
            clear_lbl = "🗑️ Clear List" if active_store == "All Stores" else f"🗑️ Clear {active_store}"
            if st.button(clear_lbl, key="groc_clear_list", use_container_width=True):
                for item in list(filtered_selected.keys()):
                    data["selected_items"].pop(item, None)
                    _sync_item_widgets(item, False)
                save_data(data)
                st.rerun()


def render_dinners(data):
    with st.expander("🍽️ Weekly Dinners", expanded=False):
        active = [d for d in data["dinners"] if d["meal"].strip()]
        if active:
            badges = [
                f"🔗 [{d['meal']}]({d['link']})" if d["link"].strip(
                ) else f"🍴 {d['meal']}"
                for d in active
            ]
            st.markdown(" &nbsp;|&nbsp; ".join(badges))
        else:
            st.caption("No dinners planned yet.")

        with st.popover("✏️ Edit Dinners"):
            updated = []
            for i in range(5):
                c1, c2 = st.columns([1.2, 1.8])
                meal = c1.text_input(
                    f"Meal {i+1}", value=data["dinners"][i]["meal"],
                    placeholder="e.g., Ribeyes & Broccoli", label_visibility="collapsed", key=f"groc_meal_{i}"
                )
                link = c2.text_input(
                    f"Pinterest URL {i+1}", value=data["dinners"][i]["link"],
                    placeholder="Recipe / Pinterest URL (optional)", label_visibility="collapsed", key=f"groc_link_{i}"
                )
                updated.append({"meal": meal, "link": link})

            b1, b2 = st.columns(2, gap="small")
            with b1:
                if st.button("Save Dinners", type="primary", key="groc_save_dinners", use_container_width=True):
                    data["dinners"] = updated
                    save_data(data)
                    st.rerun()
            with b2:
                st.button(
                    "Clear Dinners",
                    key="groc_remove_dinners",
                    on_click=clear_all_dinners,
                    args=(data,),
                    use_container_width=True,
                )


def render_catalog(data, active_store: str):
    selected = data["selected_items"]
    catalog = get_catalog(data)
    item_stores = data.get("item_stores", {})
    item_icons = data.get("item_icons", {})

    col_search, col_manage = st.columns(
        [3.5, 1.2], gap="small", vertical_alignment="center")
    with col_search:
        query = st.text_input(
            "Search Groceries",
            placeholder="🔍 Quick filter catalog (e.g., Salt, Ribeye, Milk)...",
            label_visibility="collapsed",
            key="groc_search_query",
        ).lower()

    with col_manage:
        with st.popover("➕ Add / Edit Item", use_container_width=True):
            with st.form("groc_simple_add_form", clear_on_submit=True, border=False):
                sec_options = list(catalog.keys()) + ["+ Create New Section"]
                chosen_sec = st.selectbox(
                    "1. Choose Section", options=sec_options, key="groc_simple_sec")
                new_sec = st.text_input("New Section Name (only if creating new)",
                                        placeholder="e.g., Dyer Beef", key="groc_simple_new_sec")
                item_name = st.text_input(
                    "2. Item Name", placeholder="e.g., Ground Beef", key="groc_simple_item")
                c_st, c_ic = st.columns([2, 1])
                chosen_store = c_st.selectbox(
                    "3. Default Store", options=STORES, key="groc_simple_store")
                custom_icon = c_ic.text_input(
                    "Icon (opt)", placeholder="🥩", key="groc_simple_icon")

                b_add, b_rem = st.columns([2, 1])
                add_clicked = b_add.form_submit_button(
                    "Add to List & Catalog", type="primary", use_container_width=True)
                rem_clicked = b_rem.form_submit_button(
                    "Delete Item", use_container_width=True)

                if add_clicked or rem_clicked:
                    raw_cat = new_sec.strip() if chosen_sec == "+ Create New Section" else chosen_sec
                    clean_name = item_name.strip()
                    if raw_cat and clean_name:
                        target_cat = next(
                            (k for k in catalog if k.lower() == raw_cat.lower()), raw_cat)
                        custom_items = data.setdefault("custom_items", {})
                        removed_items = data.setdefault("removed_items", {})

                        if add_clicked:
                            # Remove item from any OTHER section so duplicates don't exist
                            for other_cat in list(custom_items.keys()):
                                if other_cat.lower() != target_cat.lower():
                                    custom_items[other_cat] = [
                                        i for i in custom_items[other_cat] if i.lower() != clean_name.lower()
                                    ]
                                    if not custom_items[other_cat]:
                                        custom_items.pop(other_cat, None)

                            for def_cat, def_items in DEFAULT_CATALOG.items():
                                if def_cat.lower() != target_cat.lower():
                                    if any(i.lower() == clean_name.lower() for i in def_items):
                                        rem_k = next(
                                            (k for k in removed_items if k.lower() == def_cat.lower()), def_cat)
                                        rem_l = removed_items.setdefault(
                                            rem_k, [])
                                        if not any(i.lower() == clean_name.lower() for i in rem_l):
                                            rem_l.append(clean_name)

                            rem_cat_key = next(
                                (k for k in removed_items if k.lower() == target_cat.lower()), None)
                            if rem_cat_key:
                                removed_items[rem_cat_key] = [
                                    i for i in removed_items[rem_cat_key] if i.lower() != clean_name.lower()
                                ]
                                if not removed_items[rem_cat_key]:
                                    removed_items.pop(rem_cat_key, None)

                            custom_cat_key = next(
                                (k for k in custom_items if k.lower() == target_cat.lower()), target_cat)
                            custom_list = custom_items.setdefault(
                                custom_cat_key, [])
                            existing_match = next(
                                (i for i in catalog.get(target_cat, [])
                                 if i.lower() == clean_name.lower()),
                                None,
                            )
                            canonical_name = existing_match if existing_match else clean_name
                            if not existing_match:
                                custom_list.append(canonical_name)

                            data.setdefault("item_stores", {})[
                                canonical_name] = chosen_store
                            if custom_icon.strip():
                                data.setdefault("item_icons", {})[
                                    canonical_name] = custom_icon.strip()

                            new_qty = selected.get(canonical_name, 0) + 1
                            selected[canonical_name] = new_qty
                            _sync_item_widgets(canonical_name, True, new_qty)
                            st.session_state[f"groc_open_cat_{target_cat}"] = True

                        elif rem_clicked:
                            custom_cat_key = next(
                                (k for k in custom_items if k.lower() == target_cat.lower()), None)
                            if custom_cat_key:
                                custom_items[custom_cat_key] = [
                                    i for i in custom_items[custom_cat_key] if i.lower() != clean_name.lower()
                                ]
                                if not custom_items[custom_cat_key]:
                                    custom_items.pop(custom_cat_key, None)

                            default_cat_key = next(
                                (k for k in DEFAULT_CATALOG if k.lower() == target_cat.lower()), None)
                            if default_cat_key and any(i.lower() == clean_name.lower() for i in DEFAULT_CATALOG[default_cat_key]):
                                rem_cat_key = next((k for k in removed_items if k.lower(
                                ) == default_cat_key.lower()), default_cat_key)
                                rem_list = removed_items.setdefault(
                                    rem_cat_key, [])
                                if not any(i.lower() == clean_name.lower() for i in rem_list):
                                    rem_list.append(clean_name)

                            sel_match = next(
                                (k for k in selected if k.lower() == clean_name.lower()), None)
                            if sel_match:
                                selected.pop(sel_match, None)
                                _sync_item_widgets(sel_match, False)

                        save_data(data)
                        st.rerun()

    matched_cats = []
    for cat, items in catalog.items():
        visible_items = []
        for item in items:
            st_name = get_item_store(item, item_stores)
            store_ok = (active_store == "All Stores") or (
                st_name == active_store)
            query_ok = (not query) or (
                query in item.lower()) or (query in cat.lower())
            if store_ok and query_ok:
                visible_items.append(item)
        if visible_items:
            matched_cats.append((cat, visible_items))

    with st.container(key="catalog_box", border=True):
        if not matched_cats:
            st.caption(
                "No matching items in this view. Tap '➕ Add / Edit Item' above to add one.")
            return

        num_cols = min(2, len(matched_cats))
        cols = st.columns(num_cols, gap="medium", vertical_alignment="top")

        for idx, (category, items) in enumerate(matched_cats):
            with cols[idx % num_cols]:
                cat_icon = CATEGORY_ICONS.get(category, "📦")
                cat_open_key = f"groc_open_cat_{category}"
                st.session_state.setdefault(cat_open_key, False)
                is_expanded = True if query else st.session_state[cat_open_key]

                with st.expander(f"{cat_icon} {category}", expanded=is_expanded):
                    for item in items:
                        is_selected = item in selected
                        icon = get_item_icon(item, category, item_icons)
                        chk_key = f"groc_chk_{category}_{item}"
                        qty_key = f"groc_qty_{category}_{item}"

                        st.session_state[chk_key] = is_selected
                        if is_selected:
                            st.session_state[qty_key] = int(
                                selected.get(item, 1))

                        c_chk, c_qty = st.columns(
                            [3.4, 0.8], gap="small", vertical_alignment="center")
                        c_chk.checkbox(
                            f"{icon} {item}",
                            key=chk_key,
                            on_change=_on_toggle_item,
                            args=(category, item),
                        )

                        if is_selected:
                            c_qty.number_input(
                                f"Qty for {item}",
                                min_value=1,
                                max_value=99,
                                step=1,
                                label_visibility="collapsed",
                                key=qty_key,
                                on_change=_on_qty_change,
                                args=(category, item),
                            )

    components.html(LIVE_FILTER_JS, height=0)


def main():
    st.session_state.grocery_data = load_data()
    data = st.session_state.grocery_data

    st.markdown(STYLES, unsafe_allow_html=True)
    active_store, shop_mode = render_top_toolbar(data)
    render_notepad(data, active_store)

    if not shop_mode:
        render_dinners(data)
        render_catalog(data, active_store)


main()

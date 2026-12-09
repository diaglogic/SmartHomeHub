import streamlit as st
import streamlit.components.v1 as components

from utils.grocery_store import DEFAULT_CATALOG, get_catalog, load_data, save_data
from utils.grocery_styles import LIVE_FILTER_JS, STYLES


def clear_all_dinners(data):
    data["dinners"] = [{"meal": "", "link": ""} for _ in range(5)]
    for i in range(5):
        st.session_state[f"groc_meal_{i}"] = ""
        st.session_state[f"groc_link_{i}"] = ""
    save_data(data)


def render_notepad(data):
    selected = data["selected_items"]
    catalog = get_catalog(data)
    with st.container(key="notepad_box", border=True):
        st.markdown(
            '<div class="notepad-title">📝 Current Grocery Needs</div>', unsafe_allow_html=True)
        if not selected:
            st.markdown(
                '<div class="notepad-line" style="color: #d8e8df;">Your notepad is empty. Check items below to add them.</div>',
                unsafe_allow_html=True
            )
        else:
            grouped = {}
            matched_items = set()
            for category, cat_items in catalog.items():
                cat_selected = [(item, selected[item])
                                for item in cat_items if item in selected]
                if cat_selected:
                    grouped[category] = cat_selected
                    matched_items.update(item for item, _ in cat_selected)

            other_selected = [
                (item, qty) for item, qty in selected.items() if item not in matched_items]
            if other_selected:
                grouped["Other"] = other_selected

            num_cols = min(4, len(grouped))
            cols = st.columns(num_cols, gap="medium", vertical_alignment="top")
            for idx, (category, cat_selected) in enumerate(grouped.items()):
                with cols[idx % num_cols]:
                    st.markdown(
                        f'<div class="notepad-cat-title">{category}</div>', unsafe_allow_html=True)
                    for item, qty in cat_selected:
                        c_item, c_del = st.columns(
                            [5, 1], gap="small", vertical_alignment="center")
                        c_item.markdown(
                            f'<div class="notepad-line">• <b>{item}</b> &nbsp;—&nbsp; Qty: <b>{qty}</b></div>',
                            unsafe_allow_html=True
                        )
                        if c_del.button("✕", key=f"groc_del_{category}_{item}", help=f"Remove {item}"):
                            data["selected_items"].pop(item, None)
                            for cat in catalog:
                                chk_key = f"groc_chk_{cat}_{item}"
                                if chk_key in st.session_state:
                                    st.session_state[chk_key] = False
                                st.session_state.pop(
                                    f"groc_qty_{cat}_{item}", None)
                            save_data(data)
                            st.rerun()

    if selected:
        col_clear, _ = st.columns([1, 3])
        with col_clear:
            if st.button("🗑️ Clear List", key="groc_clear_list", use_container_width=True):
                for item in list(data["selected_items"].keys()):
                    for cat in catalog:
                        chk_key = f"groc_chk_{cat}_{item}"
                        if chk_key in st.session_state:
                            st.session_state[chk_key] = False
                        st.session_state.pop(f"groc_qty_{cat}_{item}", None)
                data["selected_items"] = {}
                save_data(data)
                st.rerun()


def render_dinners(data):
    with st.expander("🍽️ Current Week Dinner Ideas (Click to Edit / Add Pinterest Links)", expanded=True):
        active = [d for d in data["dinners"] if d["meal"].strip()]
        if active:
            badges = [
                f"🔗 [{d['meal']}]({d['link']})" if d["link"].strip(
                ) else f"🍴 {d['meal']}"
                for d in active
            ]
            st.markdown(" &nbsp;|&nbsp; ".join(badges))
        else:
            st.caption(
                "No dinners planned yet. Add meal ideas and optional Pinterest URLs below.")

        with st.popover("✏️ Edit Weekly Dinners"):
            updated = []
            for i in range(5):
                c1, c2 = st.columns([1.2, 1.8])
                meal = c1.text_input(
                    f"Meal {i+1}", value=data["dinners"][i]["meal"],
                    placeholder="e.g., Tacos", label_visibility="collapsed", key=f"groc_meal_{i}"
                )
                link = c2.text_input(
                    f"Pinterest URL {i+1}", value=data["dinners"][i]["link"],
                    placeholder="Paste Pinterest link (optional)", label_visibility="collapsed", key=f"groc_link_{i}"
                )
                updated.append({"meal": meal, "link": link})

            b1, b2 = st.columns([1, 1], gap="small")
            with b1:
                if st.button("Save Dinners", type="primary", key="groc_save_dinners", use_container_width=True):
                    data["dinners"] = updated
                    save_data(data)
                    st.rerun()
            with b2:
                st.button(
                    "Remove All Dinners",
                    key="groc_remove_dinners",
                    on_click=clear_all_dinners,
                    args=(data,),
                    use_container_width=True
                )


def render_catalog(data):
    selected = data["selected_items"]
    catalog = get_catalog(data)

    col_search, col_add = st.columns(
        [1, 1], gap="medium", vertical_alignment="center")
    with col_search:
        query = st.text_input(
            "Search Groceries",
            placeholder="🔍 Type to filter items (e.g., Milk, Chicken, Bread)...",
            label_visibility="collapsed",
            key="groc_search_query",
        ).lower()

    with col_add:
        with st.form("groc_add_item_form", clear_on_submit=True, border=False):
            c_cat, c_new_cat, c_name, c_rem, c_add = st.columns(
                [1.05, 1.05, 1.2, 0.7, 0.65], gap="small", vertical_alignment="center"
            )
            add_cat = c_cat.selectbox(
                "Section",
                options=list(catalog.keys()),
                index=None,
                placeholder="Choose an option",
                label_visibility="collapsed",
                key="groc_add_item_cat"
            )
            new_cat_name = c_new_cat.text_input(
                "New Section",
                placeholder="Or new section...",
                label_visibility="collapsed",
                key="groc_add_new_cat"
            )
            new_item_name = c_name.text_input(
                "Item",
                placeholder="➕ Item name...",
                label_visibility="collapsed",
                key="groc_add_item_name"
            )
            remove_submitted = c_rem.form_submit_button(
                "Remove", use_container_width=True)
            add_submitted = c_add.form_submit_button(
                "Add", type="primary", use_container_width=True)

            if add_submitted or remove_submitted:
                raw_cat = new_cat_name.strip() if new_cat_name.strip() else (add_cat or "")
                clean_name = new_item_name.strip()
                if raw_cat and clean_name:
                    target_cat = next(
                        (k for k in catalog if k.lower() == raw_cat.lower()), raw_cat)
                    custom_items = data.setdefault("custom_items", {})
                    removed_items = data.setdefault("removed_items", {})

                    if add_submitted:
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
                        existing_lower = {i.lower()
                                          for i in catalog.get(target_cat, [])}
                        if clean_name.lower() not in existing_lower:
                            custom_list.append(clean_name)

                    elif remove_submitted:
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
                            for cat in catalog:
                                chk_key = f"groc_chk_{cat}_{sel_match}"
                                if chk_key in st.session_state:
                                    st.session_state[chk_key] = False
                                st.session_state.pop(
                                    f"groc_qty_{cat}_{sel_match}", None)

                    save_data(data)
                    st.rerun()

    matched_cats = [
        (cat, [item for item in items if query in item.lower() or query in cat.lower()])
        for cat, items in catalog.items()
    ]
    matched_cats = [(cat, items) for cat, items in matched_cats if items]

    changed = False
    with st.container(key="catalog_box", height=360, border=True):
        if not matched_cats:
            st.caption("No matching grocery items found.")
            return

        num_cols = min(6, len(matched_cats))
        cols = st.columns(num_cols, gap="small", vertical_alignment="top")

        for idx, (category, items) in enumerate(matched_cats):
            with cols[idx % num_cols]:
                st.markdown(f"**{category}**")
                for item in items:
                    was_checked = item in selected
                    c_chk, c_qty = st.columns(
                        [3.2, 0.8], gap="small", vertical_alignment="center")
                    checked = c_chk.checkbox(
                        item, value=was_checked, key=f"groc_chk_{category}_{item}")

                    if checked and not was_checked:
                        selected[item] = 1
                        changed = True
                    elif not checked and was_checked:
                        del selected[item]
                        changed = True

                    if checked:
                        qty = c_qty.number_input(
                            f"Qty for {item}", min_value=1, max_value=99,
                            value=selected.get(item, 1), step=1,
                            label_visibility="collapsed", key=f"groc_qty_{category}_{item}"
                        )
                        if qty != selected.get(item):
                            selected[item] = qty
                            changed = True

    components.html(LIVE_FILTER_JS, height=0)

    if changed:
        save_data(data)
        st.rerun()


def main():
    if "grocery_data" not in st.session_state:
        st.session_state.grocery_data = load_data()

    st.markdown(STYLES, unsafe_allow_html=True)
    render_dinners(st.session_state.grocery_data)
    render_notepad(st.session_state.grocery_data)
    st.divider()
    render_catalog(st.session_state.grocery_data)


main()

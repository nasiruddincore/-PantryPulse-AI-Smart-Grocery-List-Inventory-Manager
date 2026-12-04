from datetime import date, datetime, timedelta
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="PantrySync Studio — Smart Grocery Manager",
    page_icon="🌈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Multi-color modern UI styling
st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 45%, #fdf2f8 100%);
        }
        .hero-banner {
            background: linear-gradient(120deg, #4f46e5 0%, #06b6d4 52%, #ec4899 100%);
            padding: 1.4rem 1.75rem;
            border-radius: 18px;
            color: #ffffff;
            box-shadow: 0 12px 28px rgba(79, 70, 229, 0.18);
            margin-bottom: 1.1rem;
        }
        .hero-banner h1 {
            color: #ffffff !important;
            margin: 0;
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: -0.02em;
        }
        .hero-banner p {
            margin: 0.35rem 0 0 0;
            color: rgba(255, 255, 255, 0.92);
            font-size: 0.95rem;
        }
        .kpi-card {
            background: #ffffff;
            border-radius: 14px;
            padding: 0.9rem 1.1rem;
            border-left: 6px solid #4f46e5;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        }
        .kpi-cyan { border-left-color: #06b6d4; }
        .kpi-amber { border-left-color: #f59e0b; }
        .kpi-pink { border-left-color: #ec4899; }
        .kpi-emerald { border-left-color: #10b981; }
        .grocery-row {
            background: #ffffff;
            border-radius: 12px;
            padding: 0.65rem 0.9rem;
            margin-bottom: 0.55rem;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }
        .badge {
            display: inline-block;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
            margin-right: 0.35rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

CATEGORY_COLORS = {
    "Dairy": ("#dbeafe", "#1d4ed8"),
    "Produce": ("#dcfce7", "#15803d"),
    "Pantry": ("#fef3c7", "#b45309"),
    "Snacks": ("#fce7f3", "#be185d"),
    "Beverages": ("#e0f2fe", "#0369a1"),
    "Spices": ("#ffedd5", "#c2410c"),
    "General": ("#f1f5f9", "#334155"),
}

RECIPE_PACKS = {
    "Morning Chai & Breakfast": [
        {"item": "Amul Taaza Milk", "qty": 1.0, "unit": "L", "category": "Dairy", "aisle": "Aisle 2 — Dairy", "store": "BigBasket", "est_price": 66.0, "expiry_days": 4},
        {"item": "Farm Eggs", "qty": 6.0, "unit": "PIECE", "category": "Dairy", "aisle": "Aisle 2 — Dairy", "store": "BigBasket", "est_price": 48.0, "expiry_days": 14},
        {"item": "Whole Wheat Bread", "qty": 1.0, "unit": "PACK", "category": "Snacks", "aisle": "Aisle 5 — Bakery", "store": "DMart", "est_price": 42.0, "expiry_days": 5},
    ],
    "Quick Dal Tadka & Rice": [
        {"item": "Toor Dal", "qty": 1.0, "unit": "KG", "category": "Pantry", "aisle": "Aisle 1 — Grains", "store": "DMart", "est_price": 158.0, "expiry_days": 180},
        {"item": "Basmati Rice", "qty": 2.0, "unit": "KG", "category": "Pantry", "aisle": "Aisle 1 — Grains", "store": "DMart", "est_price": 195.0, "expiry_days": 240},
        {"item": "Desi Ghee", "qty": 0.5, "unit": "L", "category": "Dairy", "aisle": "Aisle 2 — Dairy", "store": "BigBasket", "est_price": 320.0, "expiry_days": 120},
        {"item": "Cumin Seeds (Jeera)", "qty": 100.0, "unit": "G", "category": "Spices", "aisle": "Aisle 4 — Spices", "store": "Reliance Fresh", "est_price": 65.0, "expiry_days": 180},
    ],
    "Fresh Salad & Stir-Fry": [
        {"item": "Red Tomatoes", "qty": 1.0, "unit": "KG", "category": "Produce", "aisle": "Aisle 3 — Fresh Produce", "store": "Reliance Fresh", "est_price": 38.0, "expiry_days": 5},
        {"item": "Sweet Onions", "qty": 1.5, "unit": "KG", "category": "Produce", "aisle": "Aisle 3 — Fresh Produce", "store": "Reliance Fresh", "est_price": 54.0, "expiry_days": 18},
        {"item": "Bell Peppers", "qty": 250.0, "unit": "G", "category": "Produce", "aisle": "Aisle 3 — Fresh Produce", "store": "BigBasket", "est_price": 45.0, "expiry_days": 6},
    ],
}

TODAY = date.today()

if "pantry_lots" not in st.session_state:
    st.session_state.pantry_lots = [
        {"id": "LOT-01", "item": "Amul Taaza Milk", "qty": 0.25, "unit": "L", "min_qty": 1.0, "category": "Dairy", "aisle": "Aisle 2 — Dairy", "store": "BigBasket", "unit_price": 66.0, "expiry": (TODAY + timedelta(days=1)).isoformat()},
        {"id": "LOT-02", "item": "Basmati Rice", "qty": 1.0, "unit": "KG", "min_qty": 3.0, "category": "Pantry", "aisle": "Aisle 1 — Grains", "store": "DMart", "unit_price": 98.0, "expiry": (TODAY + timedelta(days=180)).isoformat()},
        {"id": "LOT-03", "item": "Greek Yogurt", "qty": 1.0, "unit": "PACK", "min_qty": 2.0, "category": "Dairy", "aisle": "Aisle 2 — Dairy", "store": "BigBasket", "unit_price": 55.0, "expiry": (TODAY + timedelta(days=2)).isoformat()},
        {"id": "LOT-04", "item": "Red Tomatoes", "qty": 0.3, "unit": "KG", "min_qty": 1.0, "category": "Produce", "aisle": "Aisle 3 — Fresh Produce", "store": "Reliance Fresh", "unit_price": 38.0, "expiry": (TODAY + timedelta(days=2)).isoformat()},
        {"id": "LOT-05", "item": "Olive Oil", "qty": 1.0, "unit": "L", "min_qty": 0.5, "category": "Beverages", "aisle": "Aisle 4 — Oils", "store": "BigBasket", "unit_price": 540.0, "expiry": (TODAY + timedelta(days=210)).isoformat()},
    ]

if "grocery_list" not in st.session_state:
    st.session_state.grocery_list = [
        {"id": 1, "item": "Amul Taaza Milk", "qty": 1.0, "unit": "L", "min_qty": 1.0, "category": "Dairy", "aisle": "Aisle 2 — Dairy", "store": "BigBasket", "est_price": 66.0, "expiry_date": (TODAY + timedelta(days=5)).isoformat(), "source": "lowstock", "checked": False},
        {"id": 2, "item": "Red Tomatoes", "qty": 1.0, "unit": "KG", "min_qty": 1.0, "category": "Produce", "aisle": "Aisle 3 — Fresh Produce", "store": "Reliance Fresh", "est_price": 38.0, "expiry_date": (TODAY + timedelta(days=6)).isoformat(), "source": "recipe", "checked": False},
        {"id": 3, "item": "Parle-G Biscuits", "qty": 2.0, "unit": "PACK", "min_qty": 1.0, "category": "Snacks", "aisle": "Aisle 5 — Snacks", "store": "DMart", "est_price": 20.0, "expiry_date": (TODAY + timedelta(days=90)).isoformat(), "source": "manual", "checked": True},
    ]


def render_category_badge(category: str) -> str:
    bg, fg = CATEGORY_COLORS.get(category, CATEGORY_COLORS["General"])
    return f'<span class="badge" style="background:{bg};color:{fg};">{category}</span>'


def expiry_info(expiry_str: str | None) -> tuple[str, str, str]:
    if not expiry_str:
        return "No Expiry", "#e2e8f0", "#334155"
    days_left = (datetime.fromisoformat(expiry_str).date() - TODAY).days
    if days_left < 0:
        return f"Expired ({abs(days_left)}d ago)", "#fee2e2", "#b91c1c"
    if days_left <= 3:
        return f"Expiring Soon ({days_left}d)", "#fef3c7", "#b45309"
    return f"Fresh ({days_left}d)", "#dcfce7", "#15803d"


def generate_auto_grocery_items(selected_recipe: str | None = None, expiry_days: int = 3) -> list[dict]:
    existing_names = {entry["item"].strip().lower() for entry in st.session_state.grocery_list}
    generated: list[dict] = []
    next_id = max([e["id"] for e in st.session_state.grocery_list], default=0) + 1

    # 1. Low-stock & near-expiry items from pantry lots
    for lot in st.session_state.pantry_lots:
        key = lot["item"].strip().lower()
        if key in existing_names:
            continue

        days_left = (datetime.fromisoformat(lot["expiry"]).date() - TODAY).days if lot.get("expiry") else 999
        is_low = lot["qty"] < lot["min_qty"]
        is_expiring = days_left <= expiry_days

        if is_low or is_expiring:
            needed_qty = max(0.5, round(lot["min_qty"] - lot["qty"], 2)) if is_low else lot["min_qty"]
            source = "lowstock" if is_low else "expiry"
            est_cost = round(needed_qty * float(lot.get("unit_price", 50.0)), 2)
            generated.append(
                {
                    "id": next_id,
                    "item": lot["item"],
                    "qty": needed_qty,
                    "unit": lot["unit"],
                    "min_qty": lot["min_qty"],
                    "category": lot["category"],
                    "aisle": lot["aisle"],
                    "store": lot["store"],
                    "est_price": est_cost,
                    "expiry_date": (TODAY + timedelta(days=7)).isoformat(),
                    "source": source,
                    "checked": False,
                }
            )
            existing_names.add(key)
            next_id += 1

    # 2. Optional recipe pack ingredients
    if selected_recipe and selected_recipe in RECIPE_PACKS:
        for ing in RECIPE_PACKS[selected_recipe]:
            key = ing["item"].strip().lower()
            if key in existing_names:
                continue
            generated.append(
                {
                    "id": next_id,
                    "item": ing["item"],
                    "qty": ing["qty"],
                    "unit": ing["unit"],
                    "min_qty": ing["qty"],
                    "category": ing["category"],
                    "aisle": ing["aisle"],
                    "store": ing["store"],
                    "est_price": ing["est_price"],
                    "expiry_date": (TODAY + timedelta(days=ing["expiry_days"])).isoformat(),
                    "source": "recipe",
                    "checked": False,
                }
            )
            existing_names.add(key)
            next_id += 1

    return generated


# Sidebar controls & service endpoints
with st.sidebar:
    st.markdown("### ⚙️ Control & Sync")
    api_url = st.text_input("NestJS API URL", value="http://localhost:3001")
    ingest_url = st.text_input("FastAPI Ingest URL", value="http://127.0.0.1:8000")
    expiry_threshold = st.slider("Expiry Alert Window (days)", min_value=1, max_value=10, value=3)
    recipe_choice = st.selectbox("Recipe Pack for Auto-Generate", ["None"] + list(RECIPE_PACKS.keys()))

    st.markdown("---")
    if st.button("✨ Auto-Generate Grocery Items", type="primary", use_container_width=True):
        new_items = generate_auto_grocery_items(
            selected_recipe=None if recipe_choice == "None" else recipe_choice,
            expiry_days=expiry_threshold,
        )
        if new_items:
            st.session_state.grocery_list.extend(new_items)
            st.success(f"Added {len(new_items)} smart grocery item(s) with full details.")
            st.rerun()
        else:
            st.info("All suggested low-stock, expiry, or recipe items are already on your list.")

    if st.button("🧹 Clear Checked Items", use_container_width=True):
        st.session_state.grocery_list = [e for e in st.session_state.grocery_list if not e["checked"]]
        st.rerun()

# Hero Banner
st.markdown(
    """
    <div class="hero-banner">
        <h1>🌈 PantrySync Studio — Smart Grocery &amp; Inventory Hub</h1>
        <p>Auto-generate grocery items with complete stock, pricing, aisle, and expiry details — plus live barcode &amp; receipt OCR.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# KPI Row
total_list = len(st.session_state.grocery_list)
unchecked_list = sum(1 for e in st.session_state.grocery_list if not e["checked"])
est_budget = sum(float(e.get("est_price", 0.0)) for e in st.session_state.grocery_list if not e["checked"])
expiring_count = sum(
    1
    for lot in st.session_state.pantry_lots
    if lot.get("expiry") and (datetime.fromisoformat(lot["expiry"]).date() - TODAY).days <= expiry_threshold
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="kpi-card"><div style="font-size:0.8rem;color:#64748b;">Active List Items</div><div style="font-size:1.5rem;font-weight:800;color:#4f46e5;">{unchecked_list} / {total_list}</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-card kpi-emerald"><div style="font-size:0.8rem;color:#64748b;">Estimated Cart Total</div><div style="font-size:1.5rem;font-weight:800;color:#059669;">₹{est_budget:.2f}</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-card kpi-amber"><div style="font-size:0.8rem;color:#64748b;">Expiring ≤ {expiry_threshold}d</div><div style="font-size:1.5rem;font-weight:800;color:#d97706;">{expiring_count} Lots</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card kpi-pink"><div style="font-size:0.8rem;color:#64748b;">Tracked Pantry Lots</div><div style="font-size:1.5rem;font-weight:800;color:#db2777;">{len(st.session_state.pantry_lots)} Lots</div></div>', unsafe_allow_html=True)

st.write("")
tab_list, tab_details, tab_pantry, tab_scan = st.tabs(
    ["🛒 Smart Grocery List", "📋 Item Details Table", "🧊 Pantry & Expiry Lots", "📷 Barcode & Receipt OCR"]
)

with tab_list:
    col_filter, col_gen = st.columns([3, 1])
    with col_filter:
        cat_filter = st.multiselect(
            "Filter by Category",
            options=list(CATEGORY_COLORS.keys()),
            default=[],
            placeholder="All categories",
        )
    with col_gen:
        st.write("")
        if st.button("⚡ Generate Smart Items Now", use_container_width=True):
            added = generate_auto_grocery_items(
                selected_recipe=None if recipe_choice == "None" else recipe_choice,
                expiry_days=expiry_threshold,
            )
            st.session_state.grocery_list.extend(added)
            st.rerun()

    with st.expander("➕ Add Custom Item with Full Details"):
        with st.form("custom_item_form", clear_on_submit=True):
            c1, c2, c3, c4 = st.columns([3, 1, 1, 2])
            name_val = c1.text_input("Item Name", placeholder="e.g., Paneer Cubes")
            qty_val = c2.number_input("Quantity", min_value=0.1, value=1.0, step=0.5)
            unit_val = c3.selectbox("Unit", ["PIECE", "G", "KG", "ML", "L", "TBSP", "TSP", "PACK"])
            cat_val = c4.selectbox("Category", list(CATEGORY_COLORS.keys()))

            d1, d2, d3, d4 = st.columns([2, 2, 1.5, 1.5])
            aisle_val = d1.text_input("Aisle", value="Aisle 2 — Dairy")
            store_val = d2.text_input("Preferred Store", value="BigBasket")
            price_val = d3.number_input("Est. Price (₹)", min_value=0.0, value=60.0, step=5.0)
            exp_val = d4.date_input("Expected Expiry", value=TODAY + timedelta(days=7))

            if st.form_submit_button("Save Item to List") and name_val.strip():
                st.session_state.grocery_list.append(
                    {
                        "id": max([e["id"] for e in st.session_state.grocery_list], default=0) + 1,
                        "item": name_val.strip(),
                        "qty": qty_val,
                        "unit": unit_val,
                        "min_qty": qty_val,
                        "category": cat_val,
                        "aisle": aisle_val.strip() or "General",
                        "store": store_val.strip() or "Any Store",
                        "est_price": price_val,
                        "expiry_date": exp_val.isoformat(),
                        "source": "manual",
                        "checked": False,
                    }
                )
                st.rerun()

    visible_entries = [
        e for e in st.session_state.grocery_list if not cat_filter or e.get("category", "General") in cat_filter
    ]

    for idx, entry in enumerate(visible_entries):
        real_idx = next(i for i, orig in enumerate(st.session_state.grocery_list) if orig["id"] == entry["id"])
        exp_label, exp_bg, exp_fg = expiry_info(entry.get("expiry_date"))
        cat_name = entry.get("category", "General")

        st.markdown('<div class="grocery-row">', unsafe_allow_html=True)
        col_chk, col_main, col_meta = st.columns([0.45, 4.05, 2.0])
        checked = col_chk.checkbox(
            "Done",
            value=entry["checked"],
            key=f"list_chk_{entry['id']}",
            label_visibility="collapsed",
        )
        st.session_state.grocery_list[real_idx]["checked"] = checked

        title_text = f"~~{entry['item']}~~" if checked else f"**{entry['item']}**"
        col_main.markdown(
            f"{title_text} &nbsp; {render_category_badge(cat_name)} "
            f'<span class="badge" style="background:{exp_bg};color:{exp_fg};">{exp_label}</span>'
            f"<br><span style='font-size:0.84rem;color:#475569;'>"
            f"Qty: <b>{entry['qty']} {entry['unit']}</b> • Min Stock: <b>{entry.get('min_qty', entry['qty'])} {entry['unit']}</b> • "
            f"Store: <b>{entry.get('store', 'Any')}</b> • Source: <code>{entry.get('source', 'manual')}</code></span>",
            unsafe_allow_html=True,
        )
        col_meta.markdown(
            f"<div style='text-align:right;'>"
            f"<div style='font-weight:700;color:#0f172a;font-size:1rem;'>₹{float(entry.get('est_price', 0.0)):.2f}</div>"
            f"<div style='font-size:0.78rem;color:#64748b;'>{entry.get('aisle', 'General')}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

with tab_details:
    st.subheader("Complete Item Metadata & Specifications")
    if st.session_state.grocery_list:
        df_details = pd.DataFrame(st.session_state.grocery_list)
        st.dataframe(df_details, use_container_width=True, hide_index=True)
    else:
        st.info("No grocery items yet.")

with tab_pantry:
    st.subheader("Pantry Inventory Lots & Expiry Status")
    pantry_rows = []
    for lot in st.session_state.pantry_lots:
        exp_label, _, _ = expiry_info(lot.get("expiry"))
        pantry_rows.append(
            {
                "Lot ID": lot["id"],
                "Item": lot["item"],
                "Category": lot["category"],
                "Current Stock": f"{lot['qty']} {lot['unit']}",
                "Min Threshold": f"{lot['min_qty']} {lot['unit']}",
                "Store": lot["store"],
                "Aisle": lot["aisle"],
                "Unit Price (₹)": f"₹{lot['unit_price']:.2f}",
                "Expiry Status": exp_label,
            }
        )
    st.dataframe(pd.DataFrame(pantry_rows), use_container_width=True, hide_index=True)

with tab_scan:
    st.subheader("Barcode Lookup & Receipt OCR (FastAPI Ingest)")
    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("#### 🔍 Barcode Lookup")
        code_input = st.text_input("Barcode (EAN / UPC)", value="8901262010017")
        if st.button("Lookup Barcode"):
            try:
                res = requests.get(f"{ingest_url}/barcode/{code_input}", timeout=5)
                res.raise_for_status()
                st.json(res.json())
            except Exception as err:
                st.error(f"Could not reach ingest service ({ingest_url}): {err}")

    with c_right:
        st.markdown("#### 🧾 Receipt OCR Parser")
        receipt_file = st.file_uploader("Upload receipt file", type=["png", "jpg", "jpeg", "webp", "txt"])
        if st.button("Parse Receipt") and receipt_file is not None:
            try:
                files = {"file": (receipt_file.name, receipt_file.getvalue(), receipt_file.type or "application/octet-stream")}
                res = requests.post(f"{ingest_url}/ocr/receipt", files=files, timeout=10)
                res.raise_for_status()
                payload = res.json()
                st.json(payload)
                for parsed in payload.get("items", []):
                    st.session_state.grocery_list.append(
                        {
                            "id": max([e["id"] for e in st.session_state.grocery_list], default=0) + 1,
                            "item": parsed["name"],
                            "qty": parsed["qty"],
                            "unit": parsed["unit"],
                            "min_qty": parsed["qty"],
                            "category": "General",
                            "aisle": "Receipt Import",
                            "store": "Scanned Receipt",
                            "est_price": float(parsed.get("price", 0.0)),
                            "expiry_date": (TODAY + timedelta(days=7)).isoformat(),
                            "source": "import",
                            "checked": False,
                        }
                    )
                st.success("Imported receipt items into the grocery list.")
            except Exception as err:
                st.error(f"Receipt OCR request failed: {err}")
import streamlit as st

from components.ui import section_title, empty_state, badge
from database.product_repository import (
    add_product,
    get_all_products,
    get_product_by_id,
    update_product,
    archive_product,
    restore_product,
    search_product
)
from database.category_repository import get_categories
from database.unit_repository import get_units
from database.activity_repository import log_activity


def render():

    section_title(
        "Products",
        "Manage your inventory products."
    )

    categories = get_categories()
    units = get_units()

    if not categories or not units:
        empty_state(
            "⚠️",
            "Add a category and a unit first",
            "You'll need at least one category and one unit before adding products."
        )
        return

    with st.expander("➕ Add New Product", expanded=False):
        _render_add_form(categories, units)

    st.markdown("<br>", unsafe_allow_html=True)

    tab_active, tab_archived = st.tabs(["Active Products", "Archived Products"])

    with tab_active:
        _render_product_list(categories, units, active_only=True)

    with tab_archived:
        _render_product_list(categories, units, active_only=False, archived_view=True)


def _render_add_form(categories, units):

    with st.form("add_product_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            sku = st.text_input("SKU")
            name = st.text_input("Product Name")
            brand = st.text_input("Brand (optional)")
            barcode = st.text_input("Barcode (optional)")

        with col2:
            category_name = st.selectbox(
                "Category",
                options=[c["name"] for c in categories]
            )
            unit_name = st.selectbox(
                "Unit",
                options=[u["name"] for u in units]
            )
            expiry_date = st.text_input("Expiry Date (YYYY-MM-DD, optional)")

        st.markdown("<br>", unsafe_allow_html=True)

        col3, col4, col5 = st.columns(3)

        with col3:
            purchase_price = st.number_input("Purchase Price (₹)", min_value=0.0, step=0.5)
            quantity = st.number_input("Opening Stock", min_value=0, step=1)

        with col4:
            selling_price = st.number_input("Selling Price (₹)", min_value=0.0, step=0.5)
            min_stock = st.number_input("Minimum Stock", min_value=0, step=1, value=5)

        with col5:
            max_stock = st.number_input("Maximum Stock", min_value=0, step=1, value=100)

        submitted = st.form_submit_button("Add Product")

        if submitted:
            if not sku.strip() or not name.strip():
                st.error("SKU and Product Name are required.")
                return

            category_id = next(c["id"] for c in categories if c["name"] == category_name)
            unit_id = next(u["id"] for u in units if u["name"] == unit_name)

            success = add_product(
                sku.strip(),
                barcode.strip() or None,
                name.strip(),
                category_id,
                unit_id,
                brand.strip(),
                purchase_price,
                selling_price,
                int(quantity),
                int(min_stock),
                int(max_stock),
                expiry_date.strip() or None
            )

            if success:
                log_activity(
                    "product_added",
                    username=st.session_state.get("username"),
                    level="info",
                    details=f"{name.strip()} (SKU: {sku.strip()})"
                )
                st.success(f"✅ '{name}' added successfully.")
                st.rerun()
            else:
                st.error("❌ Failed to add product. SKU or barcode may already exist.")


def _stock_badge(quantity, min_stock):
    if quantity <= min_stock:
        badge("Low Stock", "red")
    elif quantity <= min_stock * 2:
        badge("Watch", "amber")
    else:
        badge("Healthy", "green")


def _render_product_list(categories, units, active_only=True, archived_view=False):

    search_term = ""
    if not archived_view:
        search_term = st.text_input(
            "🔍 Search by name, SKU, or barcode",
            key="product_search"
        )

    products = get_all_products(active_only=active_only)

    if archived_view:
        products = [p for p in products if not p["is_active"]]

    if search_term.strip():
        term = search_term.strip().lower()
        products = [
            p for p in products
            if term in p["name"].lower()
            or term in (p["sku"] or "").lower()
            or term in (p["barcode"] or "").lower()
        ]

    if not products:
        empty_state(
            "📦",
            "No archived products" if archived_view else "No products found",
            "" if archived_view else "Add your first product using the form above, or adjust your search."
        )
        return

    editing_id = st.session_state.get("editing_product_id")

    for product in products:

        with st.container():

            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 2])

            with col1:
                st.markdown(f"**{product['name']}**")
                st.caption(f"SKU: {product['sku']} · {product['category']}")

            with col2:
                st.markdown(f"₹{product['selling_price']}")
                st.caption(f"Cost: ₹{product['purchase_price']}")

            with col3:
                st.markdown(f"{product['quantity']} {product['unit']}")
                _stock_badge(product["quantity"], product["min_stock"])

            with col4:
                st.markdown(product["expiry_date"] or "No expiry")

            with col5:
                if archived_view:
                    if st.button("Restore", key=f"restore_prod_{product['id']}"):
                        restore_product(product["id"])
                        log_activity(
                            "product_restored",
                            username=st.session_state.get("username"),
                            level="info",
                            details=product["name"]
                        )
                        st.success(f"Restored '{product['name']}'")
                        st.rerun()
                else:
                    b1, b2 = st.columns(2)
                    with b1:
                        if st.button("Edit", key=f"edit_prod_{product['id']}"):
                            st.session_state["editing_product_id"] = product["id"]
                            st.rerun()
                    with b2:
                        if st.button("Archive", key=f"archive_prod_{product['id']}"):
                            archive_product(product["id"])
                            log_activity(
                                "product_archived",
                                username=st.session_state.get("username"),
                                level="info",
                                details=product["name"]
                            )
                            st.warning(f"Archived '{product['name']}'")
                            st.rerun()

            if not archived_view and editing_id == product["id"]:
                full_product = get_product_by_id(product["id"])
                _render_edit_form(full_product, categories, units)

            st.markdown(
                "<hr style='border-color:rgba(255,255,255,.06); margin:6px 0;'>",
                unsafe_allow_html=True
            )


def _render_edit_form(product, categories, units):

    with st.form(f"edit_product_form_{product['id']}"):

        st.markdown(f"**Editing: {product['name']}**")

        col1, col2 = st.columns(2)

        with col1:
            sku = st.text_input("SKU", value=product["sku"] or "")
            name = st.text_input("Product Name", value=product["name"])
            brand = st.text_input("Brand", value=product["brand"] or "")
            barcode = st.text_input("Barcode", value=product["barcode"] or "")

        with col2:
            category_names = [c["name"] for c in categories]
            unit_names = [u["name"] for u in units]

            current_category = next(
                (c["name"] for c in categories if c["id"] == product["category_id"]),
                category_names[0]
            )
            current_unit = next(
                (u["name"] for u in units if u["id"] == product["unit_id"]),
                unit_names[0]
            )

            category_name = st.selectbox(
                "Category",
                options=category_names,
                index=category_names.index(current_category)
            )
            unit_name = st.selectbox(
                "Unit",
                options=unit_names,
                index=unit_names.index(current_unit)
            )
            expiry_date = st.text_input(
                "Expiry Date (YYYY-MM-DD)",
                value=product["expiry_date"] or ""
            )

        col3, col4, col5 = st.columns(3)

        with col3:
            purchase_price = st.number_input(
                "Purchase Price (₹)", min_value=0.0, step=0.5,
                value=float(product["purchase_price"])
            )
            quantity = st.number_input(
                "Quantity", min_value=0, step=1,
                value=int(product["quantity"])
            )

        with col4:
            selling_price = st.number_input(
                "Selling Price (₹)", min_value=0.0, step=0.5,
                value=float(product["selling_price"])
            )
            min_stock = st.number_input(
                "Minimum Stock", min_value=0, step=1,
                value=int(product["min_stock"])
            )

        with col5:
            max_stock = st.number_input(
                "Maximum Stock", min_value=0, step=1,
                value=int(product["max_stock"]) if product["max_stock"] else 0
            )

        col_save, col_cancel = st.columns(2)

        with col_save:
            save = st.form_submit_button("Save Changes")

        with col_cancel:
            cancel = st.form_submit_button("Cancel")

        if save:
            category_id = next(c["id"] for c in categories if c["name"] == category_name)
            unit_id = next(u["id"] for u in units if u["name"] == unit_name)

            success = update_product(
                product["id"],
                sku.strip(),
                barcode.strip() or None,
                name.strip(),
                category_id,
                unit_id,
                brand.strip(),
                purchase_price,
                selling_price,
                int(quantity),
                int(min_stock),
                int(max_stock),
                expiry_date.strip() or None
            )

            if success:
                st.session_state["editing_product_id"] = None
                st.success("✅ Product updated.")
                st.rerun()
            else:
                st.error("❌ Update failed. Check SKU/barcode uniqueness.")

        if cancel:
            st.session_state["editing_product_id"] = None
            st.rerun()

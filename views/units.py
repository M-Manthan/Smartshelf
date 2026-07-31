import streamlit as st

from components.ui import section_title, empty_state
from database.unit_repository import (
    add_unit,
    get_units,
    archive_unit,
    restore_unit
)


def render():

    section_title(
        "Units",
        "Manage measurement units used across your products."
    )

    with st.expander("➕ Add New Unit", expanded=False):
        with st.form("add_unit_form", clear_on_submit=True):

            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input("Unit Name (e.g. Kilogram)")

            with col2:
                symbol = st.text_input("Symbol (e.g. kg)")

            description = st.text_area("Description (optional)", height=80)

            submitted = st.form_submit_button("Add Unit")

            if submitted:
                if not name.strip() or not symbol.strip():
                    st.error("Unit name and symbol are both required.")
                elif add_unit(name.strip(), symbol.strip(), description.strip()):
                    st.success(f"✅ '{name}' added successfully.")
                    st.rerun()
                else:
                    st.error("❌ A unit with that name or symbol already exists.")

    st.markdown("<br>", unsafe_allow_html=True)

    tab_active, tab_archived = st.tabs(["Active Units", "Archived Units"])

    with tab_active:
        _render_unit_list(active_only=True)

    with tab_archived:
        _render_unit_list(active_only=False, archived_view=True)


def _render_unit_list(active_only=True, archived_view=False):

    units = get_units(active_only=active_only)

    if archived_view:
        units = [u for u in units if not u["is_active"]]

    if not units:
        empty_state(
            "📏",
            "No archived units" if archived_view else "No units yet",
            "" if archived_view else "Add your first unit using the form above."
        )
        return

    for unit in units:

        col1, col2, col3, col4 = st.columns([3, 2, 4, 2])

        with col1:
            st.markdown(f"**{unit['name']}**")

        with col2:
            st.markdown(f"`{unit['symbol']}`")

        with col3:
            st.markdown(unit["description"] or "—")

        with col4:
            if archived_view:
                if st.button("Restore", key=f"restore_unit_{unit['id']}"):
                    restore_unit(unit["id"])
                    st.success(f"Restored '{unit['name']}'")
                    st.rerun()
            else:
                if st.button("Archive", key=f"archive_unit_{unit['id']}"):
                    archive_unit(unit["id"])
                    st.warning(f"Archived '{unit['name']}'")
                    st.rerun()

        st.markdown(
            "<hr style='border-color:rgba(255,255,255,.06); margin:6px 0;'>",
            unsafe_allow_html=True
        )

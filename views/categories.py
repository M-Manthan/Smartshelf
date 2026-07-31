import streamlit as st

from components.ui import section_title, empty_state, badge
from database.category_repository import (
    add_category,
    get_categories,
    archive_category,
    restore_category
)


def render():

    section_title(
        "Categories",
        "Organize your products into categories."
    )

    with st.expander("➕ Add New Category", expanded=False):
        with st.form("add_category_form", clear_on_submit=True):

            name = st.text_input("Category Name")
            description = st.text_area("Description (optional)", height=80)

            submitted = st.form_submit_button("Add Category")

            if submitted:
                if not name.strip():
                    st.error("Category name is required.")
                elif add_category(name.strip(), description.strip()):
                    st.success(f"✅ '{name}' added successfully.")
                    st.rerun()
                else:
                    st.error("❌ A category with that name already exists.")

    st.markdown("<br>", unsafe_allow_html=True)

    tab_active, tab_archived = st.tabs(["Active Categories", "Archived Categories"])

    with tab_active:
        _render_category_list(active_only=True)

    with tab_archived:
        _render_category_list(active_only=False, archived_view=True)


def _render_category_list(active_only=True, archived_view=False):

    categories = get_categories(active_only=active_only)

    if archived_view:
        categories = [c for c in categories if not c["is_active"]]

    if not categories:
        empty_state(
            "📂",
            "No archived categories" if archived_view else "No categories yet",
            "" if archived_view else "Add your first category using the form above."
        )
        return

    for category in categories:

        col1, col2, col3 = st.columns([3, 5, 2])

        with col1:
            st.markdown(f"**{category['name']}**")

        with col2:
            st.markdown(
                category["description"] or "—",
                help=None
            )

        with col3:
            if archived_view:
                if st.button("Restore", key=f"restore_cat_{category['id']}"):
                    restore_category(category["id"])
                    st.success(f"Restored '{category['name']}'")
                    st.rerun()
            else:
                if st.button("Archive", key=f"archive_cat_{category['id']}"):
                    archive_category(category["id"])
                    st.warning(f"Archived '{category['name']}'")
                    st.rerun()

        st.markdown(
            "<hr style='border-color:rgba(255,255,255,.06); margin:6px 0;'>",
            unsafe_allow_html=True
        )

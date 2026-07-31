import streamlit as st

from components.auth import logout
from database.feedback_repository import submit_feedback


def show_sidebar():

    st.sidebar.markdown("""
<div class="logo">

SMARTSHELF

</div>

<div class="subtitle">

Intelligent Inventory Management

</div>

""", unsafe_allow_html=True)

    st.sidebar.divider()

    role = st.session_state.get("role")

    pages = [

        "Dashboard",

        "Products",

        "Categories",

        "Units",

        "Sales",

        "Jimmy AI",

        "Settings"

    ]

    # Reports is currently a placeholder page — hidden for staff,
    # visible for admin/developer since it's still useful to preview.
    if role != "staff":
        pages.insert(5, "Reports")

    if role == "developer":
        pages.append("Monitoring")

    selected = st.sidebar.radio(

        "",

        pages,

        label_visibility="collapsed"

    )

    st.sidebar.divider()

    username = st.session_state.get("username", "")

    if username:
        st.sidebar.caption(f"Logged in as **{username}**")

    # Feedback goes TO the developer, so the developer account
    # doesn't need to send it to themselves.
    if role in ("admin", "staff"):
        with st.sidebar.expander("💬 Send Feedback"):
            with st.form("sidebar_feedback_form", clear_on_submit=True):
                message = st.text_area("What's working, what isn't?", height=80)
                submitted = st.form_submit_button("Send")

                if submitted:
                    success, error = submit_feedback(username, message)
                    if success:
                        st.success("Thanks! Sent.")
                    else:
                        st.error(error)

    if st.sidebar.button("Log Out", key="logout_button"):
        logout()
        st.rerun()

    return selected

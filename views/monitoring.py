import streamlit as st
import pandas as pd
from datetime import datetime

from components.ui import section_title, empty_state, badge
from database.activity_repository import (
    get_recent_activity,
    get_activity_summary,
    get_distinct_usernames
)
from database.auth_repository import get_all_users
from database.feedback_repository import get_all_feedback


def render():

    section_title(
        "Monitoring",
        "Track logins, actions, errors, and feedback across all accounts."
    )

    if st.session_state.get("role") != "developer":
        empty_state(
            "🔒",
            "Developer access only",
            "This page is reserved for app maintenance and isn't part of shop management."
        )
        return

    _render_summary()

    st.markdown("<br>", unsafe_allow_html=True)

    _render_accounts()

    st.markdown("<br>", unsafe_allow_html=True)

    _render_feedback()

    st.markdown("<br>", unsafe_allow_html=True)

    _render_activity_log()


def _render_summary():

    summary = get_activity_summary()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Logins Today", summary["logins_today"])

    with col2:
        st.metric("Failed Logins Today", summary["failed_logins_today"])

    with col3:
        st.metric("Warnings (24h)", summary["warnings_24h"])

    with col4:
        st.metric("Errors (24h)", summary["errors_24h"])


def _days_since(timestamp_str):

    if not timestamp_str:
        return None

    try:
        last = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

    return (datetime.now() - last).days


def _render_accounts():

    st.markdown("**Accounts**")
    st.caption(
        "Active = logged in within the last 7 days. Use this to spot "
        "accounts that signed up but stopped using the app."
    )

    users = get_all_users()

    if not users:
        empty_state("👤", "No accounts yet", "")
        return

    rows = []
    for u in users:
        days_since = _days_since(u["last_login"])

        if u["last_login"] is None:
            status = "🆕 Never logged in"
        elif days_since <= 7:
            status = "🟢 Active"
        elif days_since <= 30:
            status = "🟡 Quiet"
        else:
            status = "🔴 Inactive"

        rows.append({
            "Username": u["username"],
            "Role": u["role"],
            "Email": u["email"] or "—",
            "Last Login": u["last_login"] or "Never",
            "Status": status,
            "Created": u["created_at"]
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def _render_feedback():

    st.markdown("**Feedback**")

    feedback = get_all_feedback()

    if not feedback:
        empty_state(
            "💬",
            "No feedback submitted yet",
            "Feedback sent from the sidebar by admin/staff accounts will show up here."
        )
        return

    df = pd.DataFrame({
        "From": [f["username"] or "—" for f in feedback],
        "Message": [f["message"] for f in feedback],
        "When": [f["created_at"] for f in feedback]
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def _render_activity_log():

    st.markdown("**Activity Log**")

    col1, col2 = st.columns(2)

    with col1:
        level_filter = st.selectbox(
            "Filter by level",
            options=["all", "error", "warning", "info"]
        )

    with col2:
        usernames = ["all"] + get_distinct_usernames()
        user_filter = st.selectbox(
            "Filter by user",
            options=usernames
        )

    logs = get_recent_activity(limit=200, level=level_filter, username=user_filter)

    if not logs:
        empty_state(
            "📋",
            "No activity recorded yet",
            "Logins, errors, and key actions will show up here."
        )
        return

    level_icons = {"error": "🔴", "warning": "🟡", "info": "🔵"}

    df = pd.DataFrame({
        "Level": [f"{level_icons.get(l['level'], '')} {l['level']}" for l in logs],
        "User": [l["username"] or "—" for l in logs],
        "Action": [l["action"] for l in logs],
        "Details": [l["details"] or "" for l in logs],
        "When": [l["created_at"] for l in logs]
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

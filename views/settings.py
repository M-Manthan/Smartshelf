import streamlit as st

from components.ui import section_title
from database.settings_repository import (
    get_all_settings,
    set_settings,
    get_or_create_api_key,
    regenerate_api_key
)
from database.auth_repository import change_password, create_user
from database.email_service import is_smtp_configured


def render():

    section_title(
        "Settings",
        "Configure your SmartShelf application."
    )

    role = st.session_state.get("role")
    full_access = role in ("admin", "developer")

    if full_access:
        _render_store_settings()
        st.markdown("<br>", unsafe_allow_html=True)

    _render_account_section()

    st.markdown("<br>", unsafe_allow_html=True)

    if full_access:
        _render_email_settings()
        st.markdown("<br>", unsafe_allow_html=True)
        _render_api_access_section()


def _render_store_settings():

    settings = get_all_settings()

    with st.form("settings_form"):

        st.markdown("**Store Details**")

        store_name = st.text_input(
            "Store Name",
            value=settings.get("store_name", "")
        )

        store_contact = st.text_input(
            "Contact Number / Email (optional)",
            value=settings.get("store_contact", "")
        )

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Preferences**")

        col1, col2 = st.columns(2)

        with col1:
            currency_symbol = st.text_input(
                "Currency Symbol",
                value=settings.get("currency_symbol", "₹"),
                max_chars=3
            )

        with col2:
            low_stock_threshold = st.number_input(
                "Default Low Stock Threshold",
                min_value=0,
                step=1,
                value=int(settings.get("low_stock_threshold", 5)),
                help="Used as the default minimum stock value when adding new products."
            )

        st.markdown("<br>", unsafe_allow_html=True)

        submitted = st.form_submit_button("Save Settings")

        if submitted:
            if not store_name.strip():
                st.error("Store name cannot be empty.")
            elif not currency_symbol.strip():
                st.error("Currency symbol cannot be empty.")
            else:
                set_settings({
                    "store_name": store_name.strip(),
                    "store_contact": store_contact.strip(),
                    "currency_symbol": currency_symbol.strip(),
                    "low_stock_threshold": str(int(low_stock_threshold))
                })
                st.success("✅ Settings saved.")
                st.rerun()


def _render_account_section():

    st.markdown("**Account**")

    current_username = st.session_state.get("username", "")
    current_role = st.session_state.get("role", "staff")

    st.caption(f"Logged in as **{current_username}** ({current_role})")

    with st.expander("🔑 Change Password", expanded=False):
        with st.form("change_password_form", clear_on_submit=True):

            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")

            submitted = st.form_submit_button("Update Password")

            if submitted:
                if new_password != confirm_password:
                    st.error("New passwords do not match.")
                else:
                    success, error = change_password(
                        current_username, current_password, new_password
                    )
                    if success:
                        st.success("✅ Password updated.")
                    else:
                        st.error(f"❌ {error}")

    if current_role in ("admin", "developer"):
        with st.expander("👤 Add Staff Account", expanded=False):
            with st.form("add_staff_form", clear_on_submit=True):

                new_username = st.text_input("Username")
                new_email = st.text_input("Email (required, used for password recovery)")
                new_phone = st.text_input("Phone (optional)")
                new_password = st.text_input("Password", type="password")

                submitted = st.form_submit_button("Create Account")

                if submitted:
                    success, error = create_user(
                        new_username, new_password, role="staff",
                        email=new_email, phone=new_phone
                    )
                    if success:
                        st.success(f"✅ Account '{new_username}' created.")
                    else:
                        st.error(f"❌ {error}")


def _render_email_settings():

    st.markdown("**Email (for password recovery)**")

    if is_smtp_configured():
        st.caption("✅ Email is configured. Password reset codes will be sent by email.")
    else:
        st.caption(
            "⚠️ Not configured yet. Until you set this up, password reset "
            "codes will be shown on-screen instead of emailed — fine for "
            "testing, but set this up before relying on it for real."
        )

    with st.expander("✉️ Configure SMTP", expanded=False):

        settings = get_all_settings()

        st.caption(
            "For Gmail: use smtp.gmail.com, port 587, and a 16-character "
            "**App Password** (not your normal Gmail password) — generate "
            "one at myaccount.google.com/apppasswords."
        )

        with st.form("smtp_settings_form"):

            smtp_host = st.text_input("SMTP Host", value=settings.get("smtp_host", "smtp.gmail.com"))
            smtp_port = st.number_input("SMTP Port", value=int(settings.get("smtp_port", 587)), step=1)
            smtp_username = st.text_input("SMTP Username (usually your email)", value=settings.get("smtp_username", ""))
            smtp_password = st.text_input("SMTP Password / App Password", type="password")
            smtp_sender_email = st.text_input("Sender Email", value=settings.get("smtp_sender_email", ""))

            submitted = st.form_submit_button("Save Email Settings")

            if submitted:
                update = {
                    "smtp_host": smtp_host.strip(),
                    "smtp_port": str(int(smtp_port)),
                    "smtp_username": smtp_username.strip(),
                    "smtp_sender_email": smtp_sender_email.strip()
                }
                if smtp_password:
                    update["smtp_password"] = smtp_password

                set_settings(update)
                st.success("✅ Email settings saved.")
                st.rerun()


def _render_api_access_section():

    st.markdown("**External App Access**")
    st.caption(
        "Share this key with a trusted external app (like a shopping "
        "assistant) so it can read your product availability — name, "
        "price, and stock only. It cannot see or change anything else."
    )

    api_key = get_or_create_api_key()

    st.code(api_key, language=None)

    if st.button("🔄 Regenerate Key"):
        regenerate_api_key()
        st.warning("Key regenerated. The old key will stop working immediately.")
        st.rerun()

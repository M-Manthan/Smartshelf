import streamlit as st

from database.auth_repository import (
    user_count,
    create_user,
    verify_user,
    generate_otp,
    reset_password_with_otp,
    get_user_by_username,
    update_last_login
)
from database.email_service import send_otp_email, is_smtp_configured
from database.activity_repository import log_activity


def is_authenticated():
    return st.session_state.get("authenticated", False)


def logout():
    username = st.session_state.get("username")
    log_activity("logout", username=username)
    st.session_state["authenticated"] = False
    st.session_state.pop("username", None)
    st.session_state.pop("role", None)


def render_auth_gate():
    """
    Shows the first-run account setup screen, a Log In / Create Account
    toggle, or the forgot-password flow, depending on state. Returns
    once the user is authenticated; otherwise stops the script.
    """

    if is_authenticated():
        return

    if "auth_view" not in st.session_state:
        st.session_state["auth_view"] = "login"

    st.markdown("<br><br>", unsafe_allow_html=True)

    _, center, _ = st.columns([1, 1.3, 1])

    with center:

        st.markdown(
            "<div style='text-align:center; margin-bottom:20px;'>"
            "<span style='font-size:30px; font-weight:800;'>SMARTSHELF</span>"
            "</div>",
            unsafe_allow_html=True
        )

        if user_count() == 0:
            _render_first_run_setup()
        elif st.session_state["auth_view"] == "forgot_request":
            _render_forgot_password_request()
        elif st.session_state["auth_view"] == "forgot_verify":
            _render_forgot_password_verify()
        else:
            _render_login_or_signup()

    st.stop()


def _render_first_run_setup():

    st.markdown("**Create your admin account**")
    st.caption("No account exists yet. Set one up to get started.")

    with st.form("first_run_setup_form"):

        username = st.text_input("Username")
        email = st.text_input("Email (used for password recovery)")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button("Create Account")

        if submitted:
            if password != confirm_password:
                st.error("Passwords do not match.")
                return

            success, error = create_user(username, password, role="admin", email=email)

            if success:
                log_activity("account_created", username=username.strip(), level="info")
                log_activity("login_success", username=username.strip(), level="info")
                update_last_login(username.strip())
                st.session_state["authenticated"] = True
                st.session_state["username"] = username.strip()
                st.session_state["role"] = "admin"
                st.rerun()
            else:
                st.error(f"❌ {error}")


def _render_login_or_signup():

    tab_login, tab_signup = st.tabs(["Log In", "Create Account"])

    with tab_login:
        _render_login()

    with tab_signup:
        _render_signup()


def _render_login():

    with st.form("login_form"):

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button("Log In")

        if submitted:
            user = verify_user(username, password)

            if user:
                log_activity("login_success", username=user["username"], level="info")
                update_last_login(user["username"])
                st.session_state["authenticated"] = True
                st.session_state["username"] = user["username"]
                st.session_state["role"] = user["role"]
                st.rerun()
            else:
                log_activity(
                    "login_failed",
                    username=username.strip() if username else None,
                    level="warning",
                    details="Invalid username or password."
                )
                st.error("❌ Invalid username or password.")

    if st.button("Forgot password?"):
        st.session_state["auth_view"] = "forgot_request"
        st.rerun()


def _render_signup():

    st.caption("New accounts are created as staff. Ask an admin to change your role if needed.")

    with st.form("signup_form", clear_on_submit=True):

        username = st.text_input("Choose a Username")
        email = st.text_input("Email (used for password recovery)")
        password = st.text_input("Choose a Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button("Create Account")

        if submitted:
            if password != confirm_password:
                st.error("Passwords do not match.")
                return

            success, error = create_user(username, password, role="staff", email=email)

            if success:
                log_activity("account_created", username=username.strip(), level="info")
                st.success("✅ Account created. You can now log in from the Log In tab.")
            else:
                st.error(f"❌ {error}")


def _render_forgot_password_request():

    st.markdown("**Reset your password**")
    st.caption("Enter your username. We'll send a 6-digit code to your registered email.")

    with st.form("forgot_password_request_form"):

        username = st.text_input("Username")

        submitted = st.form_submit_button("Send Code")

        if submitted:
            user = get_user_by_username(username)

            if user is None:
                st.error("No account found with that username.")
                return

            if not user.get("email"):
                st.error("This account has no email on file. Contact your admin.")
                return

            otp_code = generate_otp(username)

            sent, error = False, None
            if is_smtp_configured():
                sent, error = send_otp_email(user["email"], otp_code)

            st.session_state["reset_username"] = username.strip()
            log_activity("password_reset_requested", username=username.strip(), level="info")

            if sent:
                st.session_state["dev_otp_notice"] = f"✅ A verification code was sent to {user['email']}."
            else:
                # Email isn't configured yet (or failed) — fall back to
                # showing the code directly so the flow still works.
                # This should be treated as a temporary dev fallback,
                # not a substitute for real email delivery.
                st.session_state["dev_otp_notice"] = (
                    "⚠️ Email isn't set up yet, so here's your code directly "
                    f"(configure SMTP in Settings to send this by email instead): **{otp_code}**"
                )

            st.session_state["auth_view"] = "forgot_verify"
            st.rerun()

    if st.button("← Back to login"):
        st.session_state["auth_view"] = "login"
        st.rerun()


def _render_forgot_password_verify():

    username = st.session_state.get("reset_username", "")

    st.markdown("**Enter verification code**")
    st.caption(f"Enter the 6-digit code sent for **{username}**.")

    notice = st.session_state.get("dev_otp_notice")
    if notice:
        if notice.startswith("✅"):
            st.success(notice)
        else:
            st.warning(notice)

    with st.form("forgot_password_verify_form"):

        otp_code = st.text_input("Verification Code", max_chars=6)
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")

        submitted = st.form_submit_button("Reset Password")

        if submitted:
            if new_password != confirm_password:
                st.error("Passwords do not match.")
                return

            success, error = reset_password_with_otp(username, otp_code.strip(), new_password)

            if success:
                log_activity("password_reset_completed", username=username, level="info")
                st.success("✅ Password reset. You can now log in.")
                st.session_state["auth_view"] = "login"
                st.session_state.pop("reset_username", None)
                st.session_state.pop("dev_otp_notice", None)
                st.rerun()
            else:
                log_activity(
                    "password_reset_failed",
                    username=username,
                    level="warning",
                    details=error
                )
                st.error(f"❌ {error}")

    if st.button("← Back to login"):
        st.session_state["auth_view"] = "login"
        st.session_state.pop("reset_username", None)
        st.session_state.pop("dev_otp_notice", None)
        st.rerun()

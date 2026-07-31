import smtplib
from email.mime.text import MIMEText

from database.settings_repository import get_setting


def is_smtp_configured():
    return bool(
        get_setting("smtp_host")
        and get_setting("smtp_username")
        and get_setting("smtp_password")
        and get_setting("smtp_sender_email")
    )


def send_email(to_email, subject, body):
    """
    Sends a plain-text email using the SMTP settings configured in
    Settings. Returns (True, None) on success, (False, error_message)
    on failure.
    """

    if not is_smtp_configured():
        return False, "SMTP is not configured yet."

    host = get_setting("smtp_host")
    port = int(get_setting("smtp_port") or 587)
    username = get_setting("smtp_username")
    password = get_setting("smtp_password")
    sender_email = get_setting("smtp_sender_email")

    message = MIMEText(body)
    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = to_email

    try:
        with smtplib.SMTP(host, port, timeout=10) as server:
            server.starttls()
            server.login(username, password)
            server.sendmail(sender_email, [to_email], message.as_string())

        return True, None

    except Exception as e:
        return False, str(e)


def send_otp_email(to_email, otp_code):

    subject = "Your SmartShelf password reset code"
    body = (
        f"Your verification code is: {otp_code}\n\n"
        f"This code expires in 10 minutes. If you didn't request this, "
        f"you can safely ignore this email."
    )

    return send_email(to_email, subject, body)

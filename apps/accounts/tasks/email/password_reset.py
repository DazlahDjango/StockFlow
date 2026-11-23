from apps.accounts.models.password_reset import PasswordReset
from apps.accounts.models.user import User
from apps.accounts.tasks.base import send_email, tenant_task


def beat_schedule():
    return {}


@tenant_task(name="accounts.email.send_password_reset", max_retries=3, default_retry_delay=5)
def send_password_reset_email(self, user_id, reset_id, raw_token, tenant_id=None):
    user = User.objects.filter(pk=user_id).first()
    reset = PasswordReset.objects.filter(pk=reset_id).first()
    if user is None or reset is None:
        return {"sent": False, "reason": "missing_records"}
    if not raw_token:
        return {"sent": False, "reason": "raw_token_missing"}
    frontend_url = getattr(self.app.conf, "STOCKFLOW_FRONTEND_URL", None) or "http://localhost:5173"
    reset_url = f"{frontend_url.rstrip('/')}/reset-password?token={raw_token}"
    subject = "Reset your StockFlow password"
    text_body = f"Hi {user.get_short_name()},\n\nReset your password by visiting:\n{reset_url}\n\nThis link expires in 1 hour.\n\nIf you did not request this, ignore this email.\n\n— StockFlow"
    html_body = f"<p>Hi {user.get_short_name()},</p><p>Reset your password by clicking <a href=\"{reset_url}\">this link</a>.</p><p>This link expires in 1 hour.</p><p>If you did not request this, ignore this email.</p><p>— StockFlow</p>"
    result = send_email(to=user.email, subject=subject, text_body=text_body, html_body=html_body, tags=["accounts", "password_reset"])
    return {"sent": result.get("sent", False), "recipient": user.email}
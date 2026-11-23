from apps.accounts.models.email_verification import EmailVerification
from apps.accounts.models.user import User
from apps.accounts.tasks.base import send_email, tenant_task


def beat_schedule():
    return {}


@tenant_task(name="accounts.email.send_verification", max_retries=3, default_retry_delay=5)
def send_verification_email(self, user_id, verification_id, raw_token, tenant_id=None):
    user = User.objects.filter(pk=user_id).first()
    verification = EmailVerification.objects.filter(pk=verification_id).first()
    if user is None or verification is None:
        return {"sent": False, "reason": "missing_records"}
    if not raw_token:
        return {"sent": False, "reason": "raw_token_missing"}
    frontend_url = getattr(self.app.conf, "STOCKFLOW_FRONTEND_URL", None) or "http://localhost:5173"
    verify_url = f"{frontend_url.rstrip('/')}/verify-email?token={raw_token}"
    subject = "Verify your StockFlow email"
    text_body = f"Hi {user.get_short_name()},\n\nVerify your email by visiting:\n{verify_url}\n\nThis link expires in 24 hours.\n\n— StockFlow"
    html_body = f"<p>Hi {user.get_short_name()},</p><p>Verify your email by clicking <a href=\"{verify_url}\">this link</a>.</p><p>This link expires in 24 hours.</p><p>— StockFlow</p>"
    result = send_email(to=user.email, subject=subject, text_body=text_body, html_body=html_body, tags=["accounts", "verification"])
    return {"sent": result.get("sent", False), "recipient": user.email}
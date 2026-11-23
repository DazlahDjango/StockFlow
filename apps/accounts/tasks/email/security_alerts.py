from apps.accounts.models.user import User
from apps.accounts.tasks.base import send_email, tenant_task


def beat_schedule():
    return {}


SECURITY_EVENT_TEMPLATES = {
    "password_changed": ("Your StockFlow password was changed", "Your password was changed. If this was not you, contact support immediately."),
    "mfa_enabled": ("Two-factor authentication enabled", "Two-factor authentication was enabled on your account."),
    "mfa_disabled": ("Two-factor authentication disabled", "Two-factor authentication was disabled on your account."),
    "session_revoked": ("A session was revoked", "A session on your account was revoked."),
    "login_new_device": ("New device sign-in", "A new device signed in to your account."),
    "api_key_created": ("API key created", "A new API key was created for your account."),
    "api_key_revoked": ("API key revoked", "An API key was revoked."),
    "account_locked": ("Account locked", "Your account was locked after repeated failed login attempts."),
    "email_changed": ("Email address changed", "Your account email address was changed."),
}


@tenant_task(name="accounts.email.send_security_alert", max_retries=1, default_retry_delay=30)
def send_security_alert_email(self, user_id, event, metadata=None, tenant_id=None):
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        return {"sent": False, "reason": "user_missing"}
    template = SECURITY_EVENT_TEMPLATES.get(event)
    if template is None:
        return {"sent": False, "reason": "unknown_event", "event": event}
    subject, body = template
    meta_lines = "\n".join(f"{k}: {v}" for k, v in (metadata or {}).items())
    text_body = f"Hi {user.get_short_name()},\n\n{body}\n\n{meta_lines}\n\n— StockFlow Security"
    html_body = f"<p>Hi {user.get_short_name()},</p><p>{body}</p>" + (f"<pre>{meta_lines}</pre>" if meta_lines else "") + "<p>— StockFlow Security</p>"
    result = send_email(to=user.email, subject=f"[StockFlow] {subject}", text_body=text_body, html_body=html_body, tags=["accounts", "security", event])
    return {"sent": result.get("sent", False), "recipient": user.email, "event": event}
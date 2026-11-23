from apps.accounts.models.user import User
from apps.accounts.tasks.base import send_email, tenant_task


def beat_schedule():
    return {}


@tenant_task(name="accounts.email.send_invitation", max_retries=5, default_retry_delay=30)
def send_invitation_email(self, email, token, tenant_id, invited_by_id=None, role_name="", expires_at=None):
    from apps.tenants.models.tenant import Tenant
    tenant = Tenant.objects.filter(pk=tenant_id).first()
    if tenant is None:
        return {"sent": False, "reason": "tenant_missing"}
    inviter = User.objects.filter(pk=invited_by_id).first() if invited_by_id else None
    frontend_url = getattr(self.app.conf, "STOCKFLOW_FRONTEND_URL", None) or "http://localhost:5173"
    accept_url = f"{frontend_url.rstrip('/')}/accept-invitation?token={token}&tenant={tenant.slug}"
    inviter_name = inviter.get_display_name() if inviter else "An administrator"
    role_line = f" as a {role_name}" if role_name else ""
    subject = f"You've been invited to join {tenant.name} on StockFlow"
    text_body = f"Hi,\n\n{inviter_name} invited you to join {tenant.name}{role_line} on StockFlow.\n\nAccept your invitation:\n{accept_url}\n\nThis invitation expires on {expires_at or 'a future date'}.\n\n— StockFlow"
    html_body = f"<p>Hi,</p><p>{inviter_name} invited you to join <strong>{tenant.name}</strong>{role_line} on StockFlow.</p><p><a href=\"{accept_url}\">Accept your invitation</a></p><p>This invitation expires on {expires_at or 'a future date'}.</p><p>— StockFlow</p>"
    result = send_email(to=email, subject=subject, text_body=text_body, html_body=html_body, tags=["accounts", "invitation"])
    return {"sent": result.get("sent", False), "recipient": email}
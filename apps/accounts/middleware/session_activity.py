from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin

from apps.accounts.constants import SESSION_IDLE_TIMEOUT
from apps.accounts.models.session import Session


class SessionActivityMiddleware(MiddlewareMixin):
    TOUCH_INTERVAL_SECONDS = 60

    def process_request(self, request):
        session_id = getattr(request, "session_id", "")
        if not session_id:
            return None
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            return None
        session = Session.objects.for_tenant(tenant).filter(pk=session_id).first()
        if session is None:
            return None
        now = timezone.now()
        if (now - session.last_activity_at).total_seconds() < self.TOUCH_INTERVAL_SECONDS:
            return None
        idle_cutoff = now - timezone.timedelta(seconds=SESSION_IDLE_TIMEOUT)
        if session.last_activity_at < idle_cutoff:
            session.revoke(reason="expired")
            request.session_id = ""
            request.user = request.user.__class__.objects.none().first() if hasattr(request.user.__class__, "objects") else request.user
            request.auth_error = "session_idle_expired"
            return None
        session.touch_activity()
        return None
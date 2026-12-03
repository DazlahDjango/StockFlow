from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin

from apps.accounts.constants import SESSION_IDLE_TIMEOUT, SessionRevokeReason
from apps.accounts.models.session import Session


class SessionActivityMiddleware(MiddlewareMixin):
    TOUCH_INTERVAL_SECONDS = 60

    def process_request(self, request):
        session = getattr(request, "account_session", None)
        session_id = getattr(request, "session_id", "")
        if session is None and session_id:
            session = self._load_session(request, session_id)
        if session is None:
            return None
        now = timezone.now()
        if (now - session.last_activity_at).total_seconds() < self.TOUCH_INTERVAL_SECONDS:
            return None
        idle_cutoff = now - timezone.timedelta(seconds=SESSION_IDLE_TIMEOUT)
        if session.last_activity_at < idle_cutoff:
            session.revoke(reason=SessionRevokeReason.EXPIRED)
            request.session_id = ""
            request.account_session = None
            request.user = AnonymousUser()
            request.actor = None
            request.access_context = None
            request.platform_admin = False
            request.auth_method = "anonymous"
            request.auth_error = "session_idle_expired"
            return None
        session.touch_activity()
        return None

    def _load_session(self, request, session_id):
        if getattr(request, "platform_admin", False):
            return Session.objects.platform().filter(pk=session_id).first()
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            return None
        return Session.objects.for_tenant(tenant).filter(pk=session_id).first()

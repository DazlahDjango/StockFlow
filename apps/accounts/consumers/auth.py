from dataclasses import dataclass


@dataclass(frozen=True)
class WebSocketActor:
    user_id: str
    tenant_id: str
    session_id: str
    email: str
    auth_method: str = "jwt"

    @property
    def group_name(self):
        return f"accounts.user.{self.user_id}"

    @property
    def tenant_group_name(self):
        return f"accounts.tenant.{self.tenant_id}"

    @property
    def session_group_name(self):
        return f"accounts.session.{self.session_id}"


def extract_token_from_scope(scope):
    headers = dict(scope.get("headers") or [])
    auth_header = headers.get(b"authorization", b"").decode("utf-8", errors="ignore")
    if auth_header.startswith("Bearer "):
        return auth_header[len("Bearer "):].strip()
    query_string = scope.get("query_string", b"").decode("utf-8", errors="ignore")
    for part in query_string.split("&"):
        if part.startswith("token="):
            return part[len("token="):]
    protocols = [p.strip() for p in (scope.get("subprotocols") or [])]
    for protocol in protocols:
        if protocol.startswith("bearer."):
            return protocol[len("bearer."):]
    return ""


def authenticate_token(token):
    from rest_framework_simplejwt.exceptions import TokenError
    from rest_framework_simplejwt.tokens import AccessToken
    try:
        decoded = AccessToken(token)
    except TokenError:
        return None
    if decoded.get("purpose") == "mfa":
        return None
    return {"user_id": str(decoded.get("user_id")), "tenant_id": str(decoded.get("tenant_id")), "session_id": str(decoded.get("session_id")), "jti": str(decoded.get("jti"))}


def validate_session(decoded, tenant):
    from apps.accounts.models.session import Session
    if decoded is None or tenant is None:
        return None
    session = Session.objects.for_tenant(tenant).filter(pk=decoded.get("session_id")).first()
    if session is None or not session.is_active:
        return None
    if str(session.token_jti) != str(decoded.get("jti")):
        return None
    return session


def build_actor(decoded, user, tenant, session_id):
    return WebSocketActor(user_id=str(user.id), tenant_id=str(tenant.id), session_id=str(session_id), email=user.email, auth_method="jwt")
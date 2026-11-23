def _resolve_tenant(slug):
    from apps.tenants.models.tenant import Tenant
    if not slug:
        return None
    return Tenant.objects.filter(slug=slug).first()


def _resolve_user(user_id):
    from apps.accounts.models.user import User
    return User.objects.filter(pk=user_id).first()


class JWTAuthMiddleware:
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        from apps.accounts.consumers.auth import authenticate_token, build_actor, extract_token_from_scope, validate_session
        token = extract_token_from_scope(scope)
        decoded = authenticate_token(token) if token else None
        scope = dict(scope)
        scope.setdefault("accounts", {})
        scope["accounts"]["authenticated"] = False
        if decoded is not None:
            scope["accounts"]["token"] = decoded
            scope["accounts"]["authenticated"] = True
        return await self.inner(scope, receive, send)


class TenantScopeMiddleware:
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        from apps.accounts.consumers.auth import build_actor, validate_session
        path_params = scope.get("url_route", {}).get("kwargs", {}) or {}
        tenant_slug = path_params.get("tenant_slug", "")
        tenant = _resolve_tenant(tenant_slug)
        scope = dict(scope)
        scope.setdefault("accounts", {})
        scope["accounts"]["tenant"] = tenant
        if tenant is None:
            scope["accounts"]["authenticated"] = False
            return await self.inner(scope, receive, send)
        token_payload = scope["accounts"].get("token")
        if token_payload is None:
            scope["accounts"]["authenticated"] = False
            return await self.inner(scope, receive, send)
        if str(token_payload.get("tenant_id")) != str(tenant.id):
            scope["accounts"]["authenticated"] = False
            return await self.inner(scope, receive, send)
        session = validate_session(token_payload, tenant)
        if session is None:
            scope["accounts"]["authenticated"] = False
            return await self.inner(scope, receive, send)
        user = _resolve_user(token_payload.get("user_id"))
        if user is None or not user.can_authenticate:
            scope["accounts"]["authenticated"] = False
            return await self.inner(scope, receive, send)
        scope["accounts"]["user"] = user
        scope["accounts"]["actor"] = build_actor(token_payload, user, tenant, token_payload.get("session_id"))
        scope["accounts"]["authenticated"] = True
        return await self.inner(scope, receive, send)
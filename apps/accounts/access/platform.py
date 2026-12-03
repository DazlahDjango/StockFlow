from apps.accounts.services.authorization.rbac import AccessContext
from apps.common.constants import UserRole


def is_platform_operator(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    return bool(getattr(user, "is_platform_operator", False))


def is_platform_superadmin(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    return bool(getattr(user, "is_platform_superadmin", False))


def build_platform_context(user, *, tenant=None, session_id=""):
    tenant_id = "" if tenant is None else str(tenant.id)
    return AccessContext(
        user_id=str(user.id),
        tenant_id=tenant_id,
        membership_id="",
        role_codes=frozenset({UserRole.SYSTEM_ADMIN}),
        permission_codes=frozenset(),
        is_tenant_owner=False,
        is_tenant_admin=False,
        is_platform_admin=True,
        is_superuser=True,
    )


def platform_actor_for(user, tenant=None):
    from apps.accounts.access.actor import Actor
    tenant_id = "" if tenant is None else str(tenant.id)
    return Actor(
        user_id=str(user.id),
        tenant_id=tenant_id,
        membership_id="",
        email=getattr(user, "email", ""),
        user_type=getattr(user, "user_type", ""),
        role_codes=frozenset({UserRole.SYSTEM_ADMIN}),
        permission_codes=frozenset(),
        is_tenant_owner=False,
        is_tenant_admin=False,
        is_platform_admin=True,
        is_superuser=True,
    )


def attach_access(request, *, user, context, session=None, auth_method="jwt"):
    from apps.accounts.access.actor import Actor, ActorResolver
    request.user = user
    request.auth_method = auth_method
    request.session_id = str(session.id) if session is not None else ""
    request.account_session = session
    request.access_context = context
    request.platform_admin = bool(context.is_platform_admin and context.is_superuser)
    ActorResolver.attach_context(request, context=context)
    actor = Actor.from_access_context(
        context,
        email=getattr(user, "email", ""),
        user_type=getattr(user, "user_type", ""),
        session_id=request.session_id,
        ip_address=getattr(request, "client_ip", "") or "",
        user_agent=getattr(request, "client_user_agent", "") or "",
        auth_method=auth_method,
    )
    ActorResolver.attach(request, actor=actor)
    request.actor = actor
    return actor

from apps.accounts.access.actor import Actor, ActorResolver

__all__ = ["ProcurementActorResolver", "resolve_procurement_actor", "require_procurement_actor"]


class ProcurementActorResolver:
    ACTOR_KEY = "procurement.actor"
    ACCESS_CONTEXT_KEY = "procurement.access_context"

    @staticmethod
    def resolve(request):
        actor = getattr(request, ProcurementActorResolver.ACTOR_KEY, None)
        if actor is not None:
            return actor
        return ActorResolver.resolve(request)

    @staticmethod
    def attach(request, *, actor):
        setattr(request, ProcurementActorResolver.ACTOR_KEY, actor)
        return actor

    @staticmethod
    def attach_context(request, *, context):
        setattr(request, ProcurementActorResolver.ACCESS_CONTEXT_KEY, context)
        return context

    @staticmethod
    def is_authenticated(actor):
        return ActorResolver.is_authenticated(actor)


def _build_actor_from_request(request):
    user = getattr(request, "user", None)
    tenant = getattr(request, "tenant", None)
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    from apps.accounts.access.platform import is_platform_superadmin, platform_actor_for
    if is_platform_superadmin(user):
        actor = platform_actor_for(user, tenant)
        ProcurementActorResolver.attach(request, actor=actor)
        return actor
    if tenant is None:
        return None
    from apps.tenants.constants import ADMIN_ROLES, OWNER_ROLES
    from apps.tenants.models import TenantMembership
    from apps.procurement.access.policies import PROCUREMENT_POLICIES

    membership = getattr(request, "tenant_membership", None)
    if membership is None:
        membership = TenantMembership.objects.resolve_for(user, tenant)
    if membership is None:
        return None

    is_owner = membership.role in OWNER_ROLES or tenant.owner_id == user.pk
    is_admin = membership.role in ADMIN_ROLES or is_owner
    permission_codes = frozenset(
        perm
        for policy in PROCUREMENT_POLICIES
        if is_admin or not policy.requires_admin
        for perm in policy.required_permissions
    )
    actor = Actor(
        user_id=str(user.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk),
        email=getattr(user, "email", ""),
        user_type=getattr(user, "user_type", ""),
        role_codes=frozenset([membership.role]) if membership.role else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=is_owner,
        is_tenant_admin=is_admin,
        is_superuser=bool(getattr(user, "is_superuser", False)),
    )
    ProcurementActorResolver.attach(request, actor=actor)
    return actor


def resolve_procurement_actor(request):
    actor = getattr(request, "procurement_actor", None)
    if actor is not None:
        return actor
    actor = _build_actor_from_request(request)
    return actor if actor is not None else ProcurementActorResolver.resolve(request)


def require_procurement_actor(request):
    actor = resolve_procurement_actor(request)
    if actor is None or not actor.is_authenticated or not actor.user_id:
        from apps.accounts.exceptions import AuthenticationError
        raise AuthenticationError(message="Authentication required.", code="not_authenticated")
    return actor
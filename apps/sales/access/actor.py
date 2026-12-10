# apps/sales/access/actor.py

from dataclasses import dataclass, field

from apps.accounts.access.actor import Actor, ActorResolver
from apps.accounts.access.platform import is_platform_superadmin, platform_actor_for
from apps.accounts.exceptions import AuthenticationError
from apps.sales.access.policies import SALES_POLICIES
from apps.tenants.constants import ADMIN_ROLES, OWNER_ROLES


@dataclass(frozen=True)
class SalesActor(Actor):
    warehouse_ids: frozenset = field(default_factory=frozenset)
    sales_policy_snapshot: dict = field(default_factory=dict)
    can_override_price: bool = False
    can_override_discount: bool = False
    max_discount_percent: float = 0.0
    can_approve_orders: bool = False
    can_cancel_orders: bool = False
    can_approve_returns: bool = False
    can_write_off_returns: bool = False
    can_view_reports: bool = False
    can_export: bool = False

    def to_actor(self):
        return Actor(
            user_id=self.user_id,
            tenant_id=self.tenant_id,
            membership_id=self.membership_id,
            email=self.email,
            user_type=self.user_type,
            role_codes=self.role_codes,
            permission_codes=self.permission_codes,
            is_tenant_owner=self.is_tenant_owner,
            is_tenant_admin=self.is_tenant_admin,
            is_platform_admin=self.is_platform_admin,
            is_superuser=self.is_superuser,
            is_authenticated=self.is_authenticated,
            session_id=self.session_id,
            ip_address=self.ip_address,
            user_agent=self.user_agent,
            auth_method=self.auth_method,
        )


class SalesActorResolver:
    SALES_ACTOR_KEY = "sales.actor"

    @staticmethod
    def resolve(request):
        actor = getattr(request, SalesActorResolver.SALES_ACTOR_KEY, None)
        if actor is not None:
            return actor
        return None

    @staticmethod
    def attach(request, *, actor):
        setattr(request, SalesActorResolver.SALES_ACTOR_KEY, actor)
        request.sales_actor = actor
        return actor

    @staticmethod
    def is_authenticated(actor):
        return bool(actor and actor.is_authenticated and actor.user_id)


def _collect_permissions(*, is_admin, warehouse_scope):
    permission_codes = set()
    for policy in SALES_POLICIES:
        if not is_admin and policy.requires_admin:
            continue
        permission_codes.update(policy.required_permissions)
    if warehouse_scope:
        permission_codes.update({"sales.warehouse.scoped"})
    return frozenset(permission_codes)


def _collect_warehouse_ids(user, tenant):
    from apps.warehouse.models import UserWarehouseAssignment
    if user is None or tenant is None:
        return frozenset()
    ids = UserWarehouseAssignment.objects.filter(tenant=tenant, user=user, is_deleted=False).values_list("warehouse_id", flat=True)
    return frozenset(ids)


def _load_policy_snapshot(tenant):
    from apps.sales.models import SalesPolicy
    if tenant is None:
        return {}
    rows = SalesPolicy.objects.for_tenant(tenant).enabled().values_list("key", "value")
    snapshot = {}
    for key, value in rows:
        snapshot[key] = value
    return snapshot


def _resolve_boolean(snapshot, key, default=False):
    value = snapshot.get(key)
    if isinstance(value, bool):
        return value
    if isinstance(value, dict):
        flag = value.get("value")
        if isinstance(flag, bool):
            return flag
    return default


def _resolve_number(snapshot, key, default=0.0):
    value = snapshot.get(key)
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, dict):
        raw = value.get("value")
        if isinstance(raw, (int, float)):
            return float(raw)
    return float(default)


def _build_sales_actor(request):
    user = getattr(request, "user", None)
    tenant = getattr(request, "tenant", None)
    if user is None or not getattr(user, "is_authenticated", False):
        return None

    if is_platform_superadmin(user):
        base = platform_actor_for(user, tenant)
        ActorResolver.attach(request, actor=base)
        sales_actor = SalesActor(
            user_id=base.user_id,
            tenant_id=base.tenant_id,
            membership_id=base.membership_id,
            email=base.email,
            user_type=base.user_type,
            role_codes=base.role_codes,
            permission_codes=_collect_permissions(is_admin=True, warehouse_scope=False),
            is_tenant_owner=base.is_tenant_owner,
            is_tenant_admin=base.is_tenant_admin,
            is_platform_admin=base.is_platform_admin,
            is_superuser=base.is_superuser,
            is_authenticated=base.is_authenticated,
            session_id=base.session_id,
            ip_address=base.ip_address,
            user_agent=base.user_agent,
            auth_method=base.auth_method,
            warehouse_ids=frozenset(),
            sales_policy_snapshot=_load_policy_snapshot(tenant),
            can_override_price=True,
            can_override_discount=True,
            max_discount_percent=100.0,
            can_approve_orders=True,
            can_cancel_orders=True,
            can_approve_returns=True,
            can_write_off_returns=True,
            can_view_reports=True,
            can_export=True,
        )
        SalesActorResolver.attach(request, actor=sales_actor)
        return sales_actor

    if tenant is None:
        return None

    from apps.tenants.models import TenantMembership
    membership = getattr(request, "tenant_membership", None)
    if membership is None:
        membership = TenantMembership.objects.resolve_for(user, tenant)
    if membership is None:
        return None

    is_owner = membership.role in OWNER_ROLES or tenant.owner_id == user.pk
    is_admin = membership.role in ADMIN_ROLES or is_owner
    warehouse_ids = _collect_warehouse_ids(user, tenant)
    policy_snapshot = _load_policy_snapshot(tenant)
    permission_codes = _collect_permissions(is_admin=is_admin, warehouse_scope=bool(warehouse_ids))

    price_override_allowed = _resolve_boolean(policy_snapshot, "price_override_allowed", default=is_admin)
    discount_override_allowed = _resolve_boolean(policy_snapshot, "allow_manual_discount", default=is_admin)
    max_discount_percent = _resolve_number(policy_snapshot, "max_manual_discount_percent", default=0.0)

    sales_actor = SalesActor(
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
        warehouse_ids=warehouse_ids,
        sales_policy_snapshot=policy_snapshot,
        can_override_price=bool(price_override_allowed),
        can_override_discount=bool(discount_override_allowed),
        max_discount_percent=max_discount_percent,
        can_approve_orders=is_admin,
        can_cancel_orders=is_admin,
        can_approve_returns=is_admin,
        can_write_off_returns=is_admin,
        can_view_reports=is_admin,
        can_export=is_admin,
    )
    ActorResolver.attach(request, actor=sales_actor.to_actor())
    SalesActorResolver.attach(request, actor=sales_actor)
    return sales_actor


def resolve_sales_actor(request):
    actor = SalesActorResolver.resolve(request)
    if actor is not None:
        return actor
    actor = _build_sales_actor(request)
    if actor is not None:
        return actor
    base = ActorResolver.resolve(request)
    if base is None:
        return None
    return SalesActor(
        user_id=base.user_id,
        tenant_id=base.tenant_id,
        membership_id=base.membership_id,
        email=base.email,
        user_type=base.user_type,
        role_codes=base.role_codes,
        permission_codes=base.permission_codes,
        is_tenant_owner=base.is_tenant_owner,
        is_tenant_admin=base.is_tenant_admin,
        is_platform_admin=base.is_platform_admin,
        is_superuser=base.is_superuser,
        is_authenticated=base.is_authenticated,
        session_id=base.session_id,
        ip_address=base.ip_address,
        user_agent=base.user_agent,
        auth_method=base.auth_method,
    )


def require_sales_actor(request):
    actor = resolve_sales_actor(request)
    if actor is None or not actor.is_authenticated or not actor.user_id:
        raise AuthenticationError(message="Authentication required.", code="not_authenticated")
    return actor
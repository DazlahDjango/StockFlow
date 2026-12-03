from dataclasses import dataclass, field

from apps.accounts.services.authorization.rbac import AccessContext


@dataclass(frozen=True)
class Actor:
    user_id: str
    tenant_id: str
    membership_id: str
    email: str
    user_type: str
    role_codes: frozenset = field(default_factory=frozenset)
    permission_codes: frozenset = field(default_factory=frozenset)
    is_tenant_owner: bool = False
    is_tenant_admin: bool = False
    is_platform_admin: bool = False
    is_superuser: bool = False
    is_authenticated: bool = True
    session_id: str = ""
    ip_address: str = ""
    user_agent: str = ""
    auth_method: str = "jwt"

    @property
    def user(self):
        if not self.user_id:
            return None
        from apps.accounts.models import User
        return User.objects.filter(pk=self.user_id).first()

    def to_access_context(self):
        return AccessContext(
            user_id=self.user_id,
            tenant_id=self.tenant_id,
            membership_id=self.membership_id,
            role_codes=self.role_codes,
            permission_codes=self.permission_codes,
            is_tenant_owner=self.is_tenant_owner,
            is_tenant_admin=self.is_tenant_admin,
            is_platform_admin=self.is_platform_admin,
            is_superuser=self.is_superuser,
        )

    @classmethod
    def from_access_context(cls, context, *, email="", user_type="", session_id="", ip_address="", user_agent="", auth_method="jwt"):
        return cls(
            user_id=str(context.user_id),
            tenant_id=str(context.tenant_id),
            membership_id=str(context.membership_id),
            email=email,
            user_type=user_type,
            role_codes=context.role_codes,
            permission_codes=context.permission_codes,
            is_tenant_owner=context.is_tenant_owner,
            is_tenant_admin=context.is_tenant_admin,
            is_platform_admin=context.is_platform_admin,
            is_superuser=context.is_superuser,
            session_id=session_id,
            ip_address=ip_address,
            user_agent=user_agent,
            auth_method=auth_method,
        )


class ActorResolver:
    ANONYMOUS_ACTOR_KEY = "accounts.actor"
    ACCESS_CONTEXT_KEY = "accounts.access_context"

    @staticmethod
    def resolve(request):
        actor = getattr(request, ActorResolver.ANONYMOUS_ACTOR_KEY, None)
        if actor is not None:
            return actor
        context = getattr(request, ActorResolver.ACCESS_CONTEXT_KEY, None)
        if context is None:
            return None
        user = getattr(request, "user", None)
        return Actor.from_access_context(
            context,
            email=getattr(user, "email", "") if user else "",
            user_type=getattr(user, "user_type", "") if user else "",
            session_id=getattr(request, "session_id", ""),
            ip_address=getattr(request, "client_ip", "") or "",
            user_agent=getattr(request, "client_user_agent", "") or "",
            auth_method=getattr(request, "auth_method", "jwt"),
        )

    @staticmethod
    def attach(request, *, actor):
        setattr(request, ActorResolver.ANONYMOUS_ACTOR_KEY, actor)
        return actor

    @staticmethod
    def attach_context(request, *, context):
        setattr(request, ActorResolver.ACCESS_CONTEXT_KEY, context)
        return context

    @staticmethod
    def is_authenticated(actor):
        return bool(actor and actor.is_authenticated and actor.user_id)
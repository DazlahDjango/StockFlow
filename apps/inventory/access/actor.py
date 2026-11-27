from apps.accounts.access.actor import Actor, ActorResolver

__all__ = ["Actor", "ActorResolver", "resolve_inventory_actor", "require_inventory_actor"]


def resolve_inventory_actor(request):
    return ActorResolver.resolve(request)


def require_inventory_actor(request):
    actor = ActorResolver.resolve(request)
    if actor is None or not actor.is_authenticated or not actor.user_id:
        from apps.accounts.exceptions import AuthenticationError
        raise AuthenticationError(message="Authentication required.", code="not_authenticated")
    return actor
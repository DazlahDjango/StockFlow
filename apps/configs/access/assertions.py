from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.exceptions import PlatformAuthenticationError, PlatformContextMissingError, PlatformSuperadminRequiredError, SystemActorRequiredError


def _is_authenticated_user(user: Any) -> bool:
    return user is not None and bool(getattr(user, "is_authenticated", False))


def is_platform_superadmin(user: Any) -> bool:
    if not _is_authenticated_user(user):
        return False
    return bool(getattr(user, "is_platform_superadmin", False))


def assert_authenticated(user: Any) -> None:
    if not _is_authenticated_user(user):
        raise PlatformAuthenticationError("Authentication is required for this operation.")


def assert_platform_superadmin(user: Any) -> None:
    if not _is_authenticated_user(user):
        raise PlatformAuthenticationError("Authentication is required for platform operations.")
    if not is_platform_superadmin(user):
        raise PlatformSuperadminRequiredError("Platform superadmin privileges are required.")


def assert_platform_context(request: Any) -> None:
    if request is None:
        raise PlatformContextMissingError("Request context is required.")
    if not getattr(request, "platform_admin", False):
        raise PlatformContextMissingError("Platform admin context is required.")
    if not is_platform_superadmin(getattr(request, "user", None)):
        raise PlatformSuperadminRequiredError("Platform superadmin privileges are required.")


def assert_system_actor(actor: ConfigsActor | None) -> None:
    if actor is None or not actor.is_system:
        raise SystemActorRequiredError("A system actor is required for this operation.")


def assert_actor_can_act(actor: ConfigsActor | None) -> None:
    if actor is None:
        raise PlatformContextMissingError("Actor context is required.")
    if actor.is_system:
        return
    if not actor.is_platform_superadmin:
        raise PlatformSuperadminRequiredError("Platform superadmin privileges are required.")


def assert_actor_is_platform(actor: ConfigsActor | None) -> None:
    if actor is None or not (actor.is_platform_superadmin or actor.is_system):
        raise PlatformSuperadminRequiredError("Platform-level actor is required.")


def require_platform_superadmin(func: Any) -> Any:
    from functools import wraps

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        request = kwargs.get("request")
        if request is not None:
            assert_platform_context(request)
        actor = kwargs.get("actor")
        if actor is not None:
            assert_actor_can_act(actor)
        if request is None and actor is None:
            user = kwargs.get("user")
            assert_platform_superadmin(user)
        return func(*args, **kwargs)

    return wrapper


def require_system_actor(func: Any) -> Any:
    from functools import wraps

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        assert_system_actor(kwargs.get("actor"))
        return func(*args, **kwargs)

    return wrapper
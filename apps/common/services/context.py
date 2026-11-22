from contextlib import contextmanager
from contextvars import ContextVar


_request_var: ContextVar = ContextVar("stockflow_request", default=None)
_actor_var: ContextVar = ContextVar("stockflow_actor", default=None)
_tenant_var: ContextVar = ContextVar("stockflow_tenant", default=None)


def current_request():
    return _request_var.get()


def current_actor():
    return _actor_var.get()


def current_tenant():
    return _tenant_var.get()


@contextmanager
def request_context(*, request=None, actor=None, tenant=None):
    request_token = _request_var.set(request)
    actor_token = _actor_var.set(actor)
    tenant_token = _tenant_var.set(tenant)
    try:
        yield
    finally:
        _tenant_var.reset(tenant_token)
        _actor_var.reset(actor_token)
        _request_var.reset(request_token)


def _client_ip_from_request(request):
    if request is None:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _user_agent_from_request(request):
    if request is None:
        return ""
    return (request.META.get("HTTP_USER_AGENT") or "")[:512]
from apps.accounts.access.actor import ActorResolver
from apps.common.services.context import request_context


class RequestContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        actor = ActorResolver.resolve(request)
        tenant = getattr(request, "tenant", None)
        with request_context(request=request, actor=actor, tenant=tenant):
            return self.get_response(request)

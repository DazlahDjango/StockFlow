from apps.common.services.context import request_context


class RequestContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        actor = getattr(request, "user", None)
        if actor is not None and not getattr(actor, "is_authenticated", False):
            actor = None
        tenant = getattr(request, "tenant", None)
        with request_context(request=request, actor=actor, tenant=tenant):
            return self.get_response(request)

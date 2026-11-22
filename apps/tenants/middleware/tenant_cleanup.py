class TenantCleanupMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        request.tenant = None
        request.tenant_membership = None
        request.tenant_slug = None
        return response
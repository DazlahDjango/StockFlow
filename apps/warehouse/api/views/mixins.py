class TenantSlugMixin:
    """Strip the URL-level ``tenant_slug`` kwarg before DRF dispatches to view handlers."""

    def dispatch(self, request, *args, **kwargs):
        kwargs.pop("tenant_slug", None)
        return super().dispatch(request, *args, **kwargs)

from django.utils.deprecation import MiddlewareMixin

from apps.procurement.access.actor import ProcurementActorResolver, resolve_procurement_actor


class ProcurementContextMiddleware(MiddlewareMixin):
    def process_request(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            return None
        try:
            actor = resolve_procurement_actor(request)
        except Exception:
            actor = None
        if actor is not None:
            ProcurementActorResolver.attach(request, actor=actor)
            setattr(request, "procurement_actor", actor)
        setattr(request, "procurement_tenant", tenant)
        return None

    def process_response(self, request, response):
        return response
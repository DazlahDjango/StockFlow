from django.urls import re_path


def _get_consumers():
    from apps.accounts.consumers.notifications import NotificationConsumer
    from apps.accounts.consumers.sessions import SessionStateConsumer
    return NotificationConsumer, SessionStateConsumer


def _get_router_classes():
    from channels.routing import ProtocolTypeRouter, URLRouter
    from apps.accounts.consumers.middleware import JWTAuthMiddleware, TenantScopeMiddleware
    return ProtocolTypeRouter, URLRouter, JWTAuthMiddleware, TenantScopeMiddleware


def websocket_urlpatterns():
    NotificationConsumer, SessionStateConsumer = _get_consumers()
    return [
        re_path(r"^/ws/v1/t/(?P<tenant_slug>[a-z0-9][a-z0-9-]{0,62})/accounts/notifications/$", NotificationConsumer.as_asgi()),
        re_path(r"^/ws/v1/t/(?P<tenant_slug>[a-z0-9][a-z0-9-]{0,62})/accounts/sessions/$", SessionStateConsumer.as_asgi()),
    ]


def build_application():
    ProtocolTypeRouter, URLRouter, JWTAuthMiddleware, TenantScopeMiddleware = _get_router_classes()
    return ProtocolTypeRouter({
        "websocket": JWTAuthMiddleware(TenantScopeMiddleware(URLRouter(websocket_urlpatterns()))),
    })


try:
    application = build_application()
except Exception:
    application = None


__all__ = ["application", "build_application", "websocket_urlpatterns"]
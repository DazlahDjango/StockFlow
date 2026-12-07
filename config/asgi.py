import os

from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

from apps.accounts.consumers.middleware import JWTAuthMiddleware, TenantScopeMiddleware

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

django_asgi_app = get_asgi_application()

from apps.accounts.consumers.routing import websocket_urlpatterns as accounts_ws
from apps.inventory.consumers.routing import websocket_urlpatterns as inventory_ws
from apps.procurement.consumers.routing import websocket_urlpatterns as procurement_ws

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": JWTAuthMiddleware(TenantScopeMiddleware(URLRouter(accounts_ws() + inventory_ws() + procurement_ws()))),
})
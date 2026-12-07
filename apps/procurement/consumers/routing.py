from django.urls import re_path

from apps.procurement.consumers.notifications import ProcurementNotificationConsumer


def websocket_urlpatterns():
    return [
        re_path(r"^ws/v1/procurement/notifications/?$", ProcurementNotificationConsumer.as_asgi()),
    ]
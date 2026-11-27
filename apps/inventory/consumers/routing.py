from django.urls import path

from apps.inventory.consumers.stock_updates import StockUpdatesConsumer

__all__ = ["websocket_urlpatterns"]


def websocket_urlpatterns():
    return [
        path("ws/inventory/stock/", StockUpdatesConsumer.as_asgi()),
    ]
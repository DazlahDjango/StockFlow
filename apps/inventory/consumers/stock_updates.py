import json

from channels.generic.websocket import AsyncWebsocketConsumer

from apps.accounts.access.actor import ActorResolver
from apps.inventory.access.assertions import InventoryAssertions

__all__ = ["StockUpdatesConsumer", "STOCK_GROUP_PREFIX"]


STOCK_GROUP_PREFIX = "inventory.stock"


class StockUpdatesConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        tenant = self.scope.get("tenant")
        if user is None or not getattr(user, "is_authenticated", False) or tenant is None:
            await self.close(code=4401)
            return
        try:
            InventoryAssertions.assert_tenant(getattr(user, "actor", None), getattr(tenant, "pk", tenant))
        except Exception:
            await self.close(code=4403)
            return
        self.tenant_id = str(getattr(tenant, "pk", tenant))
        self.group_name = f"{STOCK_GROUP_PREFIX}.{self.tenant_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if not text_data:
            return
        try:
            payload = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({"type": "error", "code": "invalid_payload"}))
            return
        action = payload.get("action")
        if action == "ping":
            await self.send(text_data=json.dumps({"type": "pong"}))
            return
        if action == "subscribe_product":
            product_id = payload.get("product_id")
            if product_id:
                group = f"{STOCK_GROUP_PREFIX}.{self.tenant_id}.product.{product_id}"
                await self.channel_layer.group_add(group, self.channel_name)
                await self.send(text_data=json.dumps({"type": "subscribed", "product_id": product_id}))
            return
        if action == "unsubscribe_product":
            product_id = payload.get("product_id")
            if product_id:
                group = f"{STOCK_GROUP_PREFIX}.{self.tenant_id}.product.{product_id}"
                await self.channel_layer.group_discard(group, self.channel_name)
                await self.send(text_data=json.dumps({"type": "unsubscribed", "product_id": product_id}))
            return
        await self.send(text_data=json.dumps({"type": "error", "code": "unknown_action"}))

    async def stock_event(self, event):
        await self.send(text_data=json.dumps({"type": "stock_event", "payload": event.get("payload", {})}))
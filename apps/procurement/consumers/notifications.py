import json

from channels.generic.websocket import AsyncWebsocketConsumer


class ProcurementNotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        tenant = self.scope.get("tenant")
        if user is None or not getattr(user, "is_authenticated", False) or tenant is None:
            await self.close(code=4401)
            return
        self.tenant_group = f"procurement.tenant.{tenant.pk}"
        await self.channel_layer.group_add(self.tenant_group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "tenant_group"):
            await self.channel_layer.group_discard(self.tenant_group, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if not text_data:
            return
        try:
            payload = json.loads(text_data)
        except Exception:
            return
        action = payload.get("action")
        if action == "ping":
            await self.send(text_data=json.dumps({"action": "pong"}))

    async def procurement_event(self, event):
        await self.send(text_data=json.dumps({"type": "procurement_event", "payload": event.get("payload", {})}))
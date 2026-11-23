class NotificationConsumer:
    def __init__(self, scope, receive, send):
        from channels.generic.websocket import AsyncJsonWebsocketConsumer
        self._base = AsyncJsonWebsocketConsumer
        self.scope = scope
        self.receive = receive
        self.send = send
        self.groups = []
        self.account = (scope.get("accounts") or {})

    async def connect(self):
        if not self.account.get("authenticated"):
            await self.close(code=4401)
            return
        actor = self.account.get("actor")
        tenant = self.account.get("tenant")
        self.groups = [actor.group_name, actor.tenant_group_name]
        from channels.layers import get_channel_layer
        layer = get_channel_layer()
        for group in self.groups:
            await layer.group_add(group, self.channel_name)
        await self.accept()
        await self._send_json({"type": "connected", "tenant_id": str(tenant.id), "user_id": actor.user_id})

    async def disconnect(self, code):
        from channels.layers import get_channel_layer
        layer = get_channel_layer()
        for group in self.groups:
            await layer.group_discard(group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        action = (content or {}).get("action")
        if action == "ping":
            await self._send_json({"type": "pong"})

    async def accounts_notification(self, event):
        await self._send_json({"type": "notification", "payload": event.get("payload", {})})

    async def accounts_tenant_event(self, event):
        await self._send_json({"type": "tenant_event", "payload": event.get("payload", {})})

    async def _send_json(self, payload):
        import json
        await self.send(text_data=json.dumps(payload))

    @classmethod
    def as_asgi(cls):
        from channels.generic.websocket import AsyncJsonWebsocketConsumer

        class _ASGI(AsyncJsonWebsocketConsumer):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.account = (self.scope.get("accounts") or {})
                self.groups = []

            async def connect(self):
                if not self.account.get("authenticated"):
                    await self.close(code=4401)
                    return
                actor = self.account.get("actor")
                tenant = self.account.get("tenant")
                self.groups = [actor.group_name, actor.tenant_group_name]
                from channels.layers import get_channel_layer
                layer = get_channel_layer()
                for group in self.groups:
                    await layer.group_add(group, self.channel_name)
                await self.accept()
                await self.send_json({"type": "connected", "tenant_id": str(tenant.id), "user_id": actor.user_id})

            async def disconnect(self, code):
                from channels.layers import get_channel_layer
                layer = get_channel_layer()
                for group in self.groups:
                    await layer.group_discard(group, self.channel_name)

            async def receive_json(self, content, **kwargs):
                action = (content or {}).get("action")
                if action == "ping":
                    await self.send_json({"type": "pong"})

            async def accounts_notification(self, event):
                await self.send_json({"type": "notification", "payload": event.get("payload", {})})

            async def accounts_tenant_event(self, event):
                await self.send_json({"type": "tenant_event", "payload": event.get("payload", {})})

        return _ASGI.as_asgi()
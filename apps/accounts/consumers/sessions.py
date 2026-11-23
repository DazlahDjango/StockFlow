class SessionStateConsumer:
    def __init__(self, scope, receive, send):
        self.scope = scope
        self.account = (scope.get("accounts") or {})

    @classmethod
    def as_asgi(cls):
        from channels.generic.websocket import AsyncJsonWebsocketConsumer

        class _ASGI(AsyncJsonWebsocketConsumer):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.account = (self.scope.get("accounts") or {})
                self.group = ""

            async def connect(self):
                if not self.account.get("authenticated"):
                    await self.close(code=4401)
                    return
                actor = self.account.get("actor")
                self.group = actor.session_group_name
                from channels.layers import get_channel_layer
                await get_channel_layer().group_add(self.group, self.channel_name)
                await self.accept()
                await self.send_json({"type": "connected", "session_id": actor.session_id})

            async def disconnect(self, code):
                if not self.group:
                    return
                from channels.layers import get_channel_layer
                await get_channel_layer().group_discard(self.group, self.channel_name)

            async def receive_json(self, content, **kwargs):
                action = (content or {}).get("action")
                if action == "ping":
                    await self.send_json({"type": "pong"})

            async def session_event(self, event):
                payload = event.get("payload", {})
                await self.send_json({"type": "session_event", "event": payload.get("event", ""), "payload": payload})
                if payload.get("event") in ("revoked", "logout"):
                    await self.close(code=4401)

        return _ASGI.as_asgi()
from rest_framework.renderers import JSONRenderer


class EnvelopeJSONRenderer(JSONRenderer):
    envelope = True

    def render(self, data, accepted_media_type=None, renderer_context=None):
        if not self.envelope:
            return super().render(data, accepted_media_type, renderer_context)

        response = (renderer_context or {}).get("response")
        status_code = getattr(response, "status_code", 200)

        if status_code >= 400:
            payload = data if isinstance(data, dict) and "error" in data else {"error": {"code": "error", "message": "An error occurred.", "status": status_code, "details": data}}
        elif isinstance(data, dict) and ("data" in data or "meta" in data):
            payload = data
        else:
            payload = {"data": data}

        return super().render(payload, accepted_media_type, renderer_context)


class PlainJSONRenderer(JSONRenderer):
    envelope = False
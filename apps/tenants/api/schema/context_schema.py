CONTEXT_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "data": {
            "type": "object",
            "properties": {
                "tenant": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "slug": {"type": "string"},
                        "name": {"type": "string"},
                        "status": {"type": "string"},
                    },
                },
                "membership": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "role": {"type": "string"},
                        "status": {"type": "string"},
                    },
                },
                "permissions": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
    "required": ["data"],
}
TENANT_READ_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "slug": {"type": "string"},
        "name": {"type": "string"},
        "legal_name": {"type": "string"},
        "contact_email": {"type": "string", "format": "email"},
        "contact_phone": {"type": "string"},
        "country": {"type": "string", "minLength": 2, "maxLength": 2},
        "currency": {"type": "string", "minLength": 3, "maxLength": 3},
        "timezone": {"type": "string"},
        "status": {"type": "string", "enum": ["active", "suspended", "archived"]},
        "created_at": {"type": "string", "format": "date-time"},
    },
    "required": ["id", "slug", "name", "status", "created_at"],
}

TENANT_CREATE_REQUEST_SCHEMA = {
    "type": "object",
    "properties": {
        "slug": {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]{0,62}$"},
        "name": {"type": "string", "minLength": 1, "maxLength": 200},
        "legal_name": {"type": "string", "maxLength": 255},
        "contact_email": {"type": "string", "format": "email"},
        "contact_phone": {"type": "string", "maxLength": 32},
        "country": {"type": "string", "minLength": 2, "maxLength": 2},
        "currency": {"type": "string", "minLength": 3, "maxLength": 3},
        "timezone": {"type": "string"},
    },
    "required": ["slug", "name"],
}
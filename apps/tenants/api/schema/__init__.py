from .context_schema import CONTEXT_RESPONSE_SCHEMA
from .membership_schema import MEMBERSHIP_INVITE_REQUEST_SCHEMA, MEMBERSHIP_ROLE_CHANGE_REQUEST_SCHEMA
from .tenant_schema import TENANT_CREATE_REQUEST_SCHEMA, TENANT_READ_SCHEMA

TENANT_SLUG_PATH_PARAM = {
    "name": "tenant_slug",
    "in": "path",
    "required": True,
    "schema": {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]{0,62}$"},
    "description": "Slug identifying the tenant.",
}

ERROR_ENVELOPE_SCHEMA = {
    "type": "object",
    "properties": {
        "error": {
            "type": "object",
            "properties": {
                "code": {"type": "string"},
                "message": {"type": "string"},
                "status": {"type": "integer"},
                "details": {"type": "object", "additionalProperties": True},
            },
            "required": ["code", "message", "status"],
        }
    },
    "required": ["error"],
}

DATA_ENVELOPE_SCHEMA = {
    "type": "object",
    "properties": {"data": {"type": "object"}},
    "required": ["data"],
}

PAGINATED_ENVELOPE_SCHEMA = {
    "type": "object",
    "properties": {
        "data": {"type": "array", "items": {"type": "object"}},
        "meta": {
            "type": "object",
            "properties": {
                "count": {"type": "integer"},
                "page": {"type": "integer"},
                "page_size": {"type": "integer"},
                "total_pages": {"type": "integer"},
                "next": {"type": "string", "nullable": True},
                "previous": {"type": "string", "nullable": True},
            },
        },
    },
    "required": ["data", "meta"],
}

__all__ = [
    "CONTEXT_RESPONSE_SCHEMA",
    "ERROR_ENVELOPE_SCHEMA",
    "DATA_ENVELOPE_SCHEMA",
    "MEMBERSHIP_INVITE_REQUEST_SCHEMA",
    "MEMBERSHIP_ROLE_CHANGE_REQUEST_SCHEMA",
    "PAGINATED_ENVELOPE_SCHEMA",
    "TENANT_CREATE_REQUEST_SCHEMA",
    "TENANT_READ_SCHEMA",
    "TENANT_SLUG_PATH_PARAM",
]
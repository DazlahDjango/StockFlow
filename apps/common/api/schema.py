from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.openapi import AutoSchema
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view

from apps.common.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE


TENANT_SLUG_PATH_PARAM = OpenApiParameter(name="tenant_slug", location=OpenApiParameter.PATH, description="Tenant slug identifying the active workspace.", required=True, type=str)
PAGE_PARAM = OpenApiParameter(name="page", location=OpenApiParameter.QUERY, description="Page number (1-based).", required=False, type=int)
PAGE_SIZE_PARAM = OpenApiParameter(name="page_size", location=OpenApiParameter.QUERY, description=f"Items per page (1–{MAX_PAGE_SIZE}, default {DEFAULT_PAGE_SIZE}).", required=False, type=int)
SEARCH_PARAM = OpenApiParameter(name="search", location=OpenApiParameter.QUERY, description="Free-text search.", required=False, type=str)
ORDERING_PARAM = OpenApiParameter(name="ordering", location=OpenApiParameter.QUERY, description="Comma-separated ordering fields (prefix '-' for descending).", required=False, type=str)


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


class TenantAwareAutoSchema(AutoSchema):
    def get_tags(self, operation_keys=None):
        tags = super().get_tags(operation_keys)
        return tags or ["api"]
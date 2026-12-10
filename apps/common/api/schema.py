import re

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.openapi import AutoSchema
from drf_spectacular.plumbing import (
    build_basic_type,
    build_parameter_type,
    resolve_django_path_parameter,
    resolve_regex_path_parameter,
)
from drf_spectacular.types import OpenApiTypes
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
    def get_tags(self):
        tags = super().get_tags()
        return tags or ["api"]

    def get_filter_backends(self):
        return [
            backend
            for backend in super().get_filter_backends()
            if not hasattr(backend, "base_filters")
        ]

    def _is_list_view(self, serializer=None):
        if getattr(self.view, "action", None) == "list":
            return True
        return super()._is_list_view(serializer)

    def _resolve_path_parameters(self, variables):
        parameters = []
        unresolved = []
        explicit_integer_parameters = getattr(
            self.view,
            "schema_path_integer_parameters",
            (),
        )

        for variable in variables:
            if variable == "tenant_slug":
                parameters.append(
                    build_parameter_type(
                        name=variable,
                        location=OpenApiParameter.PATH,
                        description="Tenant slug identifying the active workspace.",
                        schema=build_basic_type(OpenApiTypes.STR),
                    )
                )
                continue

            if variable in explicit_integer_parameters:
                parameters.append(
                    build_parameter_type(
                        name=variable,
                        location=OpenApiParameter.PATH,
                        description="",
                        schema=build_basic_type(OpenApiTypes.INT),
                    )
                )
                continue

            resolved = resolve_django_path_parameter(
                self.path_regex,
                variable,
                self.map_renderers("format"),
            )
            if resolved:
                parameters.append(
                    build_parameter_type(
                        name=variable,
                        location=OpenApiParameter.PATH,
                        description=resolved.get("description", ""),
                        schema=resolved["schema"],
                    )
                )
                continue

            resolved = resolve_regex_path_parameter(self.path_regex, variable)
            if resolved:
                parameters.append(resolved)
                continue

            unresolved.append(variable)

        if unresolved:
            parameters.extend(super()._resolve_path_parameters(unresolved))
        return parameters

    def get_operation_id(self):
        operation_id = super().get_operation_id()
        path_parameters = re.findall(r"\{([^}]+)\}", self.path)
        detail_parameters = [parameter for parameter in path_parameters if parameter != "tenant_slug"]
        if detail_parameters:
            operation_id += "_by_" + "_".join(detail_parameters)
        return operation_id


class TenantAwareJWTAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "apps.accounts.authentication.TenantAwareJWTAuthentication"
    name = "tenantAwareJWT"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
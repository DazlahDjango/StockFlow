from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import exceptions as drf_exceptions
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from apps.accounts.exceptions import AccountError


def accounts_exception_handler(exc, context):
    if isinstance(exc, AccountError):
        return Response(
            {"success": False, "error": {"code": exc.code, "message": exc.message, "details": exc.details or {}}},
            status=exc.status_code,
        )
    if isinstance(exc, DjangoValidationError):
        details = exc.message_dict if hasattr(exc, "message_dict") else {"detail": exc.messages}
        return Response(
            {"success": False, "error": {"code": "validation_error", "message": "Validation failed.", "details": details}},
            status=status.HTTP_400_BAD_REQUEST,
        )
    response = drf_exception_handler(exc, context)
    if response is None:
        return None
    response.data = {"success": False, "error": _normalize_drf_error(exc, response)}
    return response


def _normalize_drf_error(exc, response):
    if isinstance(exc, drf_exceptions.ValidationError):
        return {"code": "validation_error", "message": "Validation failed.", "details": response.data if isinstance(response.data, dict) else {"detail": response.data}}
    if isinstance(exc, drf_exceptions.Throttled):
        return {"code": "throttled", "message": "Too many requests.", "details": {"retry_after": str(exc.wait) if exc.wait else None}}
    if isinstance(exc, drf_exceptions.NotFound) or isinstance(exc, Http404):
        return {"code": "not_found", "message": "Resource not found.", "details": {}}
    if isinstance(exc, drf_exceptions.NotAuthenticated):
        return {"code": "not_authenticated", "message": "Authentication required.", "details": {}}
    if isinstance(exc, drf_exceptions.AuthenticationFailed):
        return {"code": "authentication_failed", "message": str(exc.detail), "details": {}}
    if isinstance(exc, drf_exceptions.PermissionDenied):
        return {"code": "permission_denied", "message": str(exc.detail), "details": {}}
    if isinstance(exc, drf_exceptions.MethodNotAllowed):
        return {"code": "method_not_allowed", "message": str(exc.detail), "details": {}}
    if isinstance(exc, drf_exceptions.UnsupportedMediaType):
        return {"code": "unsupported_media_type", "message": str(exc.detail), "details": {}}
    if isinstance(exc, drf_exceptions.ParseError):
        return {"code": "parse_error", "message": str(exc.detail), "details": {}}
    if isinstance(exc, drf_exceptions.APIException):
        return {"code": getattr(exc, "default_code", "api_error"), "message": str(exc.detail), "details": {}}
    return {"code": "internal_error", "message": "An internal error occurred.", "details": {}}
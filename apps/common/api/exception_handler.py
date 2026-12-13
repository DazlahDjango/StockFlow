# apps/common/api/exception_handler.py

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_default_handler

from apps.tenants.exceptions import (
    DomainAlreadyExists,
    DomainNotFound,
    InvitationNotFound,
    LastOwnerRemovalForbidden,
    MembershipExists,
    MembershipNotFound,
    TenantNotFound,
    TenantSlugTaken,
)
from apps.tenants.access.isolation import CrossTenantWriteForbidden
from apps.common.api.exception_registry import get_status_for_domain_error
from apps.common.exceptions import (
    BusinessRuleViolation,
    ConcurrencyError,
    ConflictError,
    DomainError,
    InsufficientStock,
    InvalidStateTransition,
    PermissionDeniedError,
    ResourceNotFound,
    TenantContextMissing,
    TenantMismatch,
)
from apps.accounts.exceptions import AccountError


_DOMAIN_STATUS_MAP = {
    TenantContextMissing: status.HTTP_400_BAD_REQUEST,
    TenantMismatch: status.HTTP_403_FORBIDDEN,
    PermissionDeniedError: status.HTTP_403_FORBIDDEN,
    CrossTenantWriteForbidden: status.HTTP_403_FORBIDDEN,
    TenantNotFound: status.HTTP_404_NOT_FOUND,
    MembershipNotFound: status.HTTP_404_NOT_FOUND,
    InvitationNotFound: status.HTTP_404_NOT_FOUND,
    DomainNotFound: status.HTTP_404_NOT_FOUND,
    ResourceNotFound: status.HTTP_404_NOT_FOUND,
    DomainAlreadyExists: status.HTTP_409_CONFLICT,
    MembershipExists: status.HTTP_409_CONFLICT,
    TenantSlugTaken: status.HTTP_409_CONFLICT,
    LastOwnerRemovalForbidden: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ConflictError: status.HTTP_409_CONFLICT,
    ConcurrencyError: status.HTTP_409_CONFLICT,
    InsufficientStock: status.HTTP_409_CONFLICT,
    InvalidStateTransition: status.HTTP_409_CONFLICT,
    BusinessRuleViolation: status.HTTP_422_UNPROCESSABLE_ENTITY,
    DomainError: status.HTTP_400_BAD_REQUEST,
}


def _envelope(*, code, message, details=None, status_code):
    payload = {
        "error": {
            "code": code,
            "message": message,
            "status": status_code,
        }
    }
    if details:
        payload["error"]["details"] = details
    return Response(payload, status=status_code)


def _status_for_domain(exc: DomainError) -> int:
    extra = get_status_for_domain_error(exc)
    if extra is not None:
        return extra
    for exc_type in type(exc).__mro__:
        if exc_type in _DOMAIN_STATUS_MAP:
            return _DOMAIN_STATUS_MAP[exc_type]
    return status.HTTP_400_BAD_REQUEST


def _normalize_validation_details(detail):
    if isinstance(detail, dict):
        return {key: _normalize_validation_details(value) for key, value in detail.items()}
    if isinstance(detail, (list, tuple)):
        return [_normalize_validation_details(item) for item in detail]
    return str(detail)


def stockflow_exception_handler(exc, context):
    if isinstance(exc, AccountError):
        return _envelope(
            code=exc.code,
            message=exc.message,
            details=exc.details or None,
            status_code=exc.status_code,
        )

    if isinstance(exc, DomainError):
        status_code = _status_for_domain(exc)
        return _envelope(code=exc.code, message=exc.message, details=exc.details or None, status_code=status_code)

    if isinstance(exc, DRFValidationError):
        return _envelope(
            code="validation_error",
            message="One or more fields are invalid.",
            details=_normalize_validation_details(exc.detail),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, DjangoValidationError):
        details = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return _envelope(
            code="validation_error",
            message="One or more fields are invalid.",
            details=_normalize_validation_details(details),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    response = drf_default_handler(exc, context)
    if response is None:
        return None

    code = "error"
    message = "An error occurred."
    details = None

    if isinstance(exc, APIException):
        code = getattr(exc, "default_code", "error")
        detail = exc.detail
        if isinstance(detail, dict):
            message = "One or more fields are invalid."
            details = _normalize_validation_details(detail)
        elif isinstance(detail, (list, tuple)):
            message = "One or more errors occurred."
            details = [str(item) for item in detail]
        else:
            message = str(detail)

    response.data = {
        "error": {
            "code": code,
            "message": message,
            "status": response.status_code,
            **({"details": details} if details else {}),
        }
    }
    return response
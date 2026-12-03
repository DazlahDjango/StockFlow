# apps/common/api/exception_registry.py

from rest_framework import status

__all__ = ["register_exception_map", "get_status_for_domain_error", "get_extra_exception_map"]


_EXTRA_STATUS_MAP: dict = {}


def register_exception_map(mapping):
    if not isinstance(mapping, dict):
        raise TypeError("Exception map must be a dict of {exception_type: http_status}.")
    for exc_type, http_status in mapping.items():
        if not isinstance(exc_type, type) or not issubclass(exc_type, BaseException):
            raise TypeError(f"Invalid exception type in map: {exc_type!r}")
        if not isinstance(http_status, int) or http_status < 100 or http_status > 599:
            raise ValueError(f"Invalid HTTP status for {exc_type.__name__}: {http_status!r}")
    _EXTRA_STATUS_MAP.update(mapping)


def get_status_for_domain_error(exc):
    for exc_type in type(exc).__mro__:
        if exc_type in _EXTRA_STATUS_MAP:
            return _EXTRA_STATUS_MAP[exc_type]
    return None


def get_extra_exception_map():
    return dict(_EXTRA_STATUS_MAP)
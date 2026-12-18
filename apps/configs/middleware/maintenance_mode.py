from __future__ import annotations

from typing import Any, Callable

from django.http import JsonResponse

from apps.configs.constants import MaintenanceScope
from apps.configs.managers.maintenance import MaintenanceWindowManager


MAINTENANCE_EXEMPT_PREFIXES: tuple[str, ...] = (
    "/api/configs/",
    "/health/",
    "/auth/",
    "/api/auth/",
    "/api/tenants/",
    "/admin/",
)


class MaintenanceModeMiddleware:
    def __init__(self, get_response: Callable[[Any], Any]) -> None:
        self.get_response = get_response

    def __call__(self, request: Any) -> Any:
        if self._is_exempt(request):
            return self.get_response(request)
        if self._is_under_maintenance(request):
            return self._maintenance_response(request)
        return self.get_response(request)

    def _is_exempt(self, request: Any) -> bool:
        path = getattr(request, "path", "") or ""
        return any(path.startswith(prefix) for prefix in MAINTENANCE_EXEMPT_PREFIXES)

    def _is_under_maintenance(self, request: Any) -> bool:
        try:
            manager = MaintenanceWindowManager()
            return manager.is_under_maintenance(scope=MaintenanceScope.SYSTEM.value)
        except Exception:
            return False

    def _maintenance_response(self, request: Any) -> JsonResponse:
        return JsonResponse({"error": "maintenance_mode", "message": "The system is currently under maintenance. Please retry later.", "status": 503}, status=503)
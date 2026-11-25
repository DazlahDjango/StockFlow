from django.conf import settings
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class APIRootView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({
            "data": {
                "name": "StockFlow API",
                "version": settings.SPECTACULAR_SETTINGS.get("VERSION", "1.0.0"),
                "description": settings.SPECTACULAR_SETTINGS.get("DESCRIPTION", "Inventory and business operations management API."),
                "documentation": {
                    "schema": request.build_absolute_uri("/api/v1/schema/"),
                    "swagger": request.build_absolute_uri("/api/v1/docs/"),
                },
                "modules": {
                    "tenants": request.build_absolute_uri("/api/v1/tenants/"),
                },
                "health": request.build_absolute_uri("/api/v1/health/"),
            },
        })


class HealthView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        from django.db import connection

        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False

        status_code = 200 if db_ok else 503
        return Response(
            {
                "data": {
                    "status": "ok" if db_ok else "degraded",
                    "database": "ok" if db_ok else "unreachable",
                },
            },
            status=status_code,
        )
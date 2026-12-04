from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.common.api.views import HealthView, AuditEventViewSet

app_name = "common"

router = DefaultRouter()
router.register(r"audit-events", AuditEventViewSet, basename="audit-event")

urlpatterns = [
    path("", include(router.urls)),
    path("health/", HealthView.as_view(), name="health"),
]
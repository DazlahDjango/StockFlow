from django.urls import path

from apps.common.api.views import APIRootView, HealthView


app_name = "common"


urlpatterns = [
    path("", APIRootView.as_view(), name="api-root"),
    path("health/", HealthView.as_view(), name="health"),
]
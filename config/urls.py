from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.accounts.api.urls import public_auth_urlpatterns, tenant_scoped_urlpatterns


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include(public_auth_urlpatterns)),
    path("api/", include("apps.common.api.urls", namespace="common")),
    path("api/t/<slug:tenant_slug>/accounts/", include(tenant_scoped_urlpatterns)),
    path("api/tenants/", include("apps.tenants.api.urls", namespace="tenants")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.accounts.api.urls import public_auth_urlpatterns, tenant_scoped_urlpatterns
from apps.catalog.api.urls import catalog_urlpatterns as tenant_catalog_urlpatterns
from apps.procurement.api.urls import procurement_urlpatterns as tenant_procurement_urlpatterns
from apps.suppliers.api.urls import supplier_urlpatterns as tenant_supplier_urlpatterns
from apps.configs.api.urls import urlpatterns as configs_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.common.api.urls", namespace="common")),
    path("api/auth/", include(public_auth_urlpatterns)),
    path("api/configs/", include((configs_urlpatterns, "configs"), namespace="configs")),
    path("api/t/<slug:tenant_slug>/accounts/", include(tenant_scoped_urlpatterns)),
    path("api/t/<slug:tenant_slug>/catalog/", include((tenant_catalog_urlpatterns, "catalog"), namespace="catalog")),
    path("api/t/<slug:tenant_slug>/warehouse/", include(("apps.warehouse.api.urls", "warehouse"), namespace="warehouse")),
    path("api/t/<slug:tenant_slug>/inventory/", include(("apps.inventory.api.urls", "inventory"), namespace="inventory")),
    path("api/t/<slug:tenant_slug>/procurement/", include((tenant_procurement_urlpatterns, "procurement"), namespace="procurement")),
    path("api/t/<slug:tenant_slug>/sales/", include(("apps.sales.api.urls", "sales"), namespace="sales")),
    path("api/t/<slug:tenant_slug>/suppliers/", include((tenant_supplier_urlpatterns, "suppliers"), namespace="suppliers")),
    path("api/t/<slug:tenant_slug>/reporting/", include(("apps.reporting.api.urls", "reporting"), namespace="reporting")),
    path("api/tenants/", include("apps.tenants.api.urls", namespace="tenants")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
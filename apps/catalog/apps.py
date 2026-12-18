from django.apps import AppConfig


class CatalogConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.catalog"
    label = "catalog"
    verbose_name = "Catalog"

    def ready(self):
        from apps.catalog import signals
        from apps.catalog.access.policies import register_catalog_policies
        from apps.catalog.access.registry import register_catalog_resources
        from apps.catalog.api.exceptions import CATALOG_STATUS_MAP
        from apps.common.api.exception_registry import register_exception_map

        register_catalog_policies()
        register_catalog_resources()
        register_exception_map(CATALOG_STATUS_MAP)
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
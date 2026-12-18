from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class WarehouseConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.warehouse"
    label = "warehouse"
    verbose_name = _("Warehouse")

    def ready(self):
        from apps.warehouse import signals  # noqa: F401
        from apps.warehouse.access.policies import register_warehouse_policies
        from apps.warehouse.access.registry import register_warehouse_resources
        from apps.warehouse.api.exceptions import register_warehouse_exceptions
        register_warehouse_policies()
        register_warehouse_resources()
        register_warehouse_exceptions()
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
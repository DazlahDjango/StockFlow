from django.apps import AppConfig

__all__ = ["InventoryConfig"]


class InventoryConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.inventory"
    label = "inventory"
    verbose_name = "Inventory"

    def ready(self):
        from apps.inventory.access.policies import register_inventory_policies
        from apps.inventory.access.registry import register_inventory_resources
        register_inventory_policies()
        register_inventory_resources()
        from apps.inventory import signals  # noqa: F401
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
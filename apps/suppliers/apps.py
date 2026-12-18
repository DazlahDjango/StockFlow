from django.apps import AppConfig


class SuppliersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.suppliers"
    label = "suppliers"
    verbose_name = "Suppliers"

    def ready(self):
        from apps.suppliers.api.exceptions import register_supplier_exceptions
        from apps.suppliers.access.policies import register_supplier_policies
        from apps.suppliers.access.registry import register_supplier_resources

        register_supplier_policies()
        register_supplier_resources()
        register_supplier_exceptions()

        from apps.suppliers import signals  # noqa: F401
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
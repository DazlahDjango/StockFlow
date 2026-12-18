from django.apps import AppConfig


class ProcurementConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.procurement"
    label = "procurement"
    verbose_name = "Procurement"

    def ready(self):
        from apps.procurement import signals  # noqa: F401
        from apps.procurement.access.policies import register_procurement_policies
        from apps.procurement.access.registry import register_procurement_resources
        from apps.procurement.api.exceptions import register_procurement_exceptions

        register_procurement_policies()
        register_procurement_resources()
        register_procurement_exceptions()
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
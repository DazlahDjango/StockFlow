from django.apps import AppConfig


class SalesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sales"
    label = "sales"
    verbose_name = "Sales"

    def ready(self):
        from apps.sales import signals  # noqa: F401
        from apps.sales.access.policies import register_sales_policies
        from apps.sales.access.registry import register_sales_resources
        from apps.sales.api.exceptions import register_sales_exceptions
        try:
            register_sales_policies()
        except Exception:
            pass
        try:
            register_sales_resources()
        except Exception:
            pass
        try:
            register_sales_exceptions()
        except Exception:
            pass
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
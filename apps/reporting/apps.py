from django.apps import AppConfig

__all__ = ["ReportingConfig"]


class ReportingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.reporting"
    label = "reporting"
    verbose_name = "Reporting"

    def ready(self):
        from apps.reporting.access.policies import register_reporting_policies
        from apps.reporting.access.registry import register_reporting_resources
        from apps.reporting.access.report_registry import register_all_report_definitions
        from apps.reporting.api.exceptions import register_reporting_exceptions
        from apps.reporting.signals import register_signals
        register_reporting_resources()
        register_reporting_policies()
        register_all_report_definitions()
        register_reporting_exceptions()
        register_signals()
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="business")
from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class TenantsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.tenants"
    label = "tenants"
    verbose_name = _("Tenants")

    def ready(self):
        from apps.tenants import signals  # noqa: F401
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="core", owner="platform", is_core=True)
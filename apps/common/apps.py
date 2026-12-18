import sys

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


_FORBIDDEN_PREFIXES = (
    "apps.accounts",
    "apps.catalog",
    "apps.inventory",
    "apps.procurement",
    "apps.reporting",
    "apps.sales",
    "apps.suppliers",
    "apps.tenants",
    "apps.warehouse",
    "apps.warehouses",
)


class CommonConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.common"
    label = "common"
    verbose_name = _("Common")

    def ready(self):
        self._import_signals()
        self._import_api_schema_extensions()
        self._verify_no_business_imports()
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="core", owner="platform", is_core=True)

    def _import_signals(self):
        from apps.common import signals  # noqa: F401

    def _import_api_schema_extensions(self):
        from apps.common.api import schema  # noqa: F401

    def _verify_no_business_imports(self):
        if any(arg in ("migrate", "makemigrations") for arg in sys.argv):
            return
        loaded = [name for name in sys.modules if name.startswith(_FORBIDDEN_PREFIXES)]
        own_modules = [m for m in loaded if m.startswith("apps.common")]
        if not own_modules:
            return
        offenders = []
        for module_name in own_modules:
            module = sys.modules.get(module_name)
            module_dict = getattr(module, "__dict__", {})
            for value in module_dict.values():
                value_module = getattr(value, "__module__", "")
                if value_module.startswith(_FORBIDDEN_PREFIXES):
                    offenders.append((module_name, value_module))
                    break
        if offenders:
            raise RuntimeError(
                "apps.common must not import from business apps: "
                + ", ".join(f"{mod} -> {dep}" for mod, dep in offenders)
            )
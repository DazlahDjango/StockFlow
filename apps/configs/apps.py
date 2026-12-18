from __future__ import annotations

from django.apps import AppConfig


class ConfigsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.configs"
    label = "configs"
    verbose_name = "Platform Configs"
    default = True

    def ready(self) -> None:
        from apps.configs import signals  # noqa: F401
        from apps.configs.api.exceptions import register_configs_exceptions
        from apps.configs.registry.register import connect_module_registration

        register_configs_exceptions()
        connect_module_registration(
            self,
            version="1.0.0",
            category="platform",
            owner="platform",
            is_core=True,
            url_prefix="/api/configs/",
            api_version="v1",
        )
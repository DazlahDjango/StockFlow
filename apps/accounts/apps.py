from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "Accounts"

    def ready(self):
        from apps.accounts import signals  # noqa: F401
        from apps.configs.registry.register import connect_module_registration

        connect_module_registration(self, category="core", owner="platform", is_core=True)
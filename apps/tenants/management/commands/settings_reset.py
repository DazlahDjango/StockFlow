from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.services import reset_settings


class Command(BaseCommand):
    help = "Reset a tenant's settings to defaults."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--fields", nargs="*", help="Field names to reset. Omit to reset all editable fields.")

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            fields = options.get("fields") or None
            settings_row = reset_settings(actor=actor, tenant=tenant, fields=fields)
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"slug": tenant.slug, "currency": settings_row.currency, "timezone": settings_row.timezone})
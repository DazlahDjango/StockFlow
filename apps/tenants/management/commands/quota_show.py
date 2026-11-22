from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import resolve_tenant
from apps.tenants.models import TenantQuota


class Command(BaseCommand):
    help = "Show quota usage for a tenant."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)

    def handle(self, *args, **options):
        try:
            tenant = resolve_tenant(options["slug"])
        except Exception as exc:
            raise CommandError(str(exc))
        rows = TenantQuota.objects.for_tenant(tenant).order_by("key")
        if not rows.exists():
            self.stdout.write("No quotas configured.")
            return
        self.stdout.write(f"{'key':<20} {'used':>8} {'limit':>8}")
        for quota in rows:
            self.stdout.write(f"{quota.key:<20} {quota.used:>8} {quota.limit:>8}")
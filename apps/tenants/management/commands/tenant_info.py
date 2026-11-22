from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import format_row, resolve_tenant
from apps.tenants.models import TenantMembership, TenantQuota


class Command(BaseCommand):
    help = "Show details of a tenant."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)

    def handle(self, *args, **options):
        try:
            tenant = resolve_tenant(options["slug"])
        except Exception as exc:
            raise CommandError(str(exc))
        member_count = TenantMembership.objects.for_tenant(tenant).active().count()
        quota_rows = TenantQuota.objects.for_tenant(tenant).order_by("key")
        rows = [
            ("id", tenant.pk),
            ("slug", tenant.slug),
            ("name", tenant.name),
            ("status", tenant.status),
            ("owner", tenant.owner.email),
            ("country", tenant.country),
            ("currency", tenant.currency),
            ("timezone", tenant.timezone),
            ("created_at", tenant.created_at.isoformat()),
            ("active_members", member_count),
        ]
        self.stdout.write(format_row(rows))
        self.stdout.write("")
        self.stdout.write("Quotas:")
        for quota in quota_rows:
            self.stdout.write(format_row([(quota.key, f"{quota.used}/{quota.limit}")]))
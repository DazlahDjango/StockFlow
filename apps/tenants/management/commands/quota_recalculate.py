from django.core.management.base import BaseCommand, CommandError

from apps.tenants.constants import QuotaKey
from apps.tenants.management.utils import resolve_tenant
from apps.tenants.tasks.quota_checks import recalculate_tenant_quota


class Command(BaseCommand):
    help = "Recalculate a tenant's quota usage (or all tenants if --slug is omitted)."

    def add_arguments(self, parser):
        parser.add_argument("--slug", help="Tenant slug. Omit to recalculate all.")
        parser.add_argument("--key", default=QuotaKey.USERS, help="Quota key to recalculate.")

    def handle(self, *args, **options):
        key = options.get("key") or QuotaKey.USERS
        if options.get("slug"):
            try:
                tenant = resolve_tenant(options["slug"])
            except Exception as exc:
                raise CommandError(str(exc))
            result = recalculate_tenant_quota(tenant.pk, key)
            self.stdout.write(self.style.SUCCESS(f"tenant={tenant.slug} key={key} used={result['used']}"))
            return
        from apps.tenants.models import TenantQuota
        from apps.tenants.tasks.quota_checks import recalculate_all_quotas
        result = recalculate_all_quotas()
        self.stdout.write(self.style.SUCCESS(f"enqueued={result['enqueued']}"))
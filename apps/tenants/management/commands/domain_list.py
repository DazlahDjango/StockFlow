from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import resolve_tenant
from apps.tenants.models import TenantDomain


class Command(BaseCommand):
    help = "List domains for a tenant."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)

    def handle(self, *args, **options):
        try:
            tenant = resolve_tenant(options["slug"])
        except Exception as exc:
            raise CommandError(str(exc))
        queryset = TenantDomain.objects.for_tenant(tenant).order_by("-is_primary", "hostname")
        if not queryset.exists():
            self.stdout.write("No domains.")
            return
        self.stdout.write(f"{'hostname':<50} {'status':<12} {'primary':<8} {'verified_at'}")
        for domain in queryset:
            verified = domain.verified_at.date().isoformat() if domain.verified_at else "-"
            self.stdout.write(f"{domain.hostname:<50} {domain.status:<12} {str(domain.is_primary):<8} {verified}")
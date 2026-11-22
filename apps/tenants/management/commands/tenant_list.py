from django.core.management.base import BaseCommand

from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant


class Command(BaseCommand):
    help = "List all tenants."

    def add_arguments(self, parser):
        parser.add_argument("--status", choices=[c[0] for c in TenantStatus.choices], help="Filter by status.")

    def handle(self, *args, **options):
        queryset = Tenant.objects.all_tenants().select_related("owner").order_by("name")
        if options.get("status"):
            queryset = queryset.filter(status=options["status"])
        if not queryset.exists():
            self.stdout.write("No tenants.")
            return
        header = f"{'slug':<30} {'status':<12} {'owner':<40} {'created_at'}"
        self.stdout.write(header)
        for tenant in queryset:
            self.stdout.write(f"{tenant.slug:<30} {tenant.status:<12} {tenant.owner.email:<40} {tenant.created_at.date()}")
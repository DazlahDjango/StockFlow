from django.core.management.base import BaseCommand, CommandError

from apps.tenants.constants import MembershipStatus
from apps.tenants.management.utils import resolve_tenant
from apps.tenants.models import TenantMembership


class Command(BaseCommand):
    help = "List members of a tenant."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--status", choices=[c[0] for c in MembershipStatus.choices], help="Filter by status.")
        parser.add_argument("--include-removed", action="store_true")

    def handle(self, *args, **options):
        try:
            tenant = resolve_tenant(options["slug"])
        except Exception as exc:
            raise CommandError(str(exc))
        queryset = TenantMembership.objects.for_tenant(tenant).with_user().order_by("user__email")
        if options.get("status"):
            queryset = queryset.filter(status=options["status"])
        elif not options.get("include_removed"):
            queryset = queryset.not_removed()
        if not queryset.exists():
            self.stdout.write("No members.")
            return
        self.stdout.write(f"{'email':<40} {'role':<24} {'status':<12} {'since'}")
        for membership in queryset:
            since = membership.accepted_at.date() if membership.accepted_at else membership.created_at.date()
            self.stdout.write(f"{membership.user.email:<40} {membership.role:<24} {membership.status:<12} {since}")
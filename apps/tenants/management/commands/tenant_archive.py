from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.services import archive_tenant


class Command(BaseCommand):
    help = "Archive a tenant (terminal state; data preserved)."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            tenant = archive_tenant(actor=actor, tenant=tenant)
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"slug": tenant.slug, "status": tenant.status, "archived_at": tenant.archived_at})
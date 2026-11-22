from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit
from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.models import Tenant


class Command(BaseCommand):
    help = "Permanently delete an archived tenant and all its data. Requires --confirm."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--confirm", action="store_true", help="Required to actually delete.")

    def handle(self, *args, **options):
        if not options["confirm"]:
            raise CommandError("Refusing to purge without --confirm.")
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
        except Exception as exc:
            raise CommandError(str(exc))
        from apps.tenants.constants import TenantStatus
        if tenant.status != TenantStatus.ARCHIVED:
            raise CommandError("Only archived tenants can be purged.")
        snapshot = {"slug": tenant.slug, "name": tenant.name, "status": tenant.status}
        with transaction.atomic():
            record_audit(
                action=AuditAction.DELETE,
                target=None,
                target_type="tenants.tenant",
                target_id=str(tenant.pk),
                before=snapshot,
                actor=actor,
                tenant=tenant,
                tenant_required=True,
            )
            tenant.delete()
        print_success(self, {"purged": snapshot["slug"], "actor": actor.email})
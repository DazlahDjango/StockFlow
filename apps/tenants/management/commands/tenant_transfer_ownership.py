from django.core.management.base import BaseCommand, CommandError

from apps.tenants.exceptions import MembershipNotFound
from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.models import TenantMembership
from apps.tenants.services import transfer_ownership


class Command(BaseCommand):
    help = "Transfer tenant ownership to another active member."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--new-owner-email", required=True, help="Email of the target user (must be an active member).")

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            new_owner = resolve_actor(options["new_owner_email"])
            membership = TenantMembership.objects.for_user_in_tenant(new_owner, tenant).active().first()
            if membership is None:
                raise MembershipNotFound(details={"email": new_owner.email})
            tenant = transfer_ownership(actor=actor, tenant=tenant, new_owner_membership=membership)
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"slug": tenant.slug, "new_owner": tenant.owner.email})
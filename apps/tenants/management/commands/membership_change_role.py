from django.core.management.base import BaseCommand, CommandError

from apps.tenants.exceptions import MembershipNotFound
from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.models import TenantMembership
from apps.tenants.services import change_role


class Command(BaseCommand):
    help = "Change a member's role."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--email", required=True, help="Target member's email.")
        parser.add_argument("--role", required=True)

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            target = resolve_actor(options["email"])
            membership = TenantMembership.objects.for_user_in_tenant(target, tenant).first()
            if membership is None:
                raise MembershipNotFound(details={"email": target.email})
            updated = change_role(actor=actor, tenant=tenant, membership=membership, new_role=options["role"])
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"email": updated.user.email, "role": updated.role})
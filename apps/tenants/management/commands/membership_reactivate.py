from django.core.management.base import BaseCommand, CommandError

from apps.tenants.exceptions import MembershipNotFound
from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.models import TenantMembership
from apps.tenants.services import reactivate_member


class Command(BaseCommand):
    help = "Reactivate a suspended member."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--email", required=True)

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            target = resolve_actor(options["email"])
            membership = TenantMembership.objects.for_user_in_tenant(target, tenant).first()
            if membership is None:
                raise MembershipNotFound()
            updated = reactivate_member(actor=actor, tenant=tenant, membership=membership)
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"email": updated.user.email, "status": updated.status})
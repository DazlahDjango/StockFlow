from django.core.management.base import BaseCommand, CommandError

from apps.tenants.exceptions import DomainNotFound
from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.models import TenantDomain
from apps.tenants.services import verify_domain


class Command(BaseCommand):
    help = "Verify a domain with its verification token."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--hostname", required=True)
        parser.add_argument("--token", required=True)

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            domain = TenantDomain.objects.for_tenant(tenant).by_hostname(options["hostname"]).first()
            if domain is None:
                raise DomainNotFound(details={"hostname": options["hostname"]})
            updated = verify_domain(actor=actor, tenant=tenant, domain=domain, verification_token=options["token"])
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"hostname": updated.hostname, "status": updated.status})
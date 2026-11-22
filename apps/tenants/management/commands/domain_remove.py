from django.core.management.base import BaseCommand, CommandError

from apps.tenants.exceptions import DomainNotFound
from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.models import TenantDomain
from apps.tenants.services import remove_domain


class Command(BaseCommand):
    help = "Remove a domain from a tenant."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--hostname", required=True)

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            domain = TenantDomain.objects.for_tenant(tenant).by_hostname(options["hostname"]).first()
            if domain is None:
                raise DomainNotFound(details={"hostname": options["hostname"]})
            remove_domain(actor=actor, tenant=tenant, domain=domain)
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"hostname": options["hostname"], "removed": True})
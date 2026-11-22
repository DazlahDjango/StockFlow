from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import resolve_actor, resolve_tenant
from apps.tenants.services import add_domain


class Command(BaseCommand):
    help = "Add a custom domain to a tenant. Prints the verification token once."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--hostname", required=True)
        parser.add_argument("--primary", action="store_true", help="Set as the tenant's primary domain.")

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            domain = add_domain(actor=actor, tenant=tenant, hostname=options["hostname"], is_primary=options.get("primary", False))
        except Exception as exc:
            raise CommandError(str(exc))
        self.stdout.write(self.style.SUCCESS("OK"))
        self.stdout.write(f"  id: {domain.pk}")
        self.stdout.write(f"  hostname: {domain.hostname}")
        self.stdout.write(f"  status: {domain.status}")
        self.stdout.write(f"  is_primary: {domain.is_primary}")
        self.stdout.write(f"  verification_token: {domain.verification_token}")
        self.stdout.write(self.style.WARNING("Publish the verification_token as a TXT record at _stockflow-verify.{hostname}"))
from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import print_success, resolve_actor
from apps.tenants.services import create_tenant


class Command(BaseCommand):
    help = "Create a new tenant and its owner membership."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True, help="Tenant slug (lowercase, alphanumeric + hyphens).")
        parser.add_argument("--name", required=True, help="Tenant display name.")
        parser.add_argument("--actor-email", required=True, help="Email of the user performing the creation (becomes owner).")
        parser.add_argument("--owner-email", help="Email of the owner, if different from actor.")
        parser.add_argument("--legal-name", default="", help="Legal entity name.")
        parser.add_argument("--contact-email", default="", help="Contact email.")
        parser.add_argument("--contact-phone", default="", help="Contact phone.")
        parser.add_argument("--country", default="KE", help="ISO 3166-1 alpha-2 country code.")
        parser.add_argument("--currency", default="KES", help="ISO 4217 currency code.")
        parser.add_argument("--timezone", default="Africa/Nairobi", help="IANA timezone.")

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            owner = resolve_actor(options.get("owner_email"), required=False) if options.get("owner_email") else None
            tenant = create_tenant(
                actor=actor,
                slug=options["slug"],
                name=options["name"],
                owner=owner,
                legal_name=options.get("legal_name", ""),
                contact_email=options.get("contact_email", ""),
                contact_phone=options.get("contact_phone", ""),
                country=options.get("country", "KE"),
                currency=options.get("currency", "KES"),
                timezone=options.get("timezone", "Africa/Nairobi"),
            )
        except (ValueError, Exception) as exc:
            raise CommandError(str(exc))
        print_success(self, {"slug": tenant.slug, "name": tenant.name, "status": tenant.status, "owner": tenant.owner.email})
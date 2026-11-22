from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import print_success, resolve_actor, resolve_tenant
from apps.tenants.services import invite_member


class Command(BaseCommand):
    help = "Invite a user to a tenant. Prints the raw token once; deliver it manually."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True)
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--email", required=True, help="Email address of the invitee.")
        parser.add_argument("--role", required=True, help="Role to assign (see UserRole choices).")

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            tenant = resolve_tenant(options["slug"])
            invitation, raw_token = invite_member(actor=actor, tenant=tenant, email=options["email"], role=options["role"])
        except Exception as exc:
            raise CommandError(str(exc))
        self.stdout.write(self.style.SUCCESS("OK"))
        self.stdout.write(f"  invitation_id: {invitation.pk}")
        self.stdout.write(f"  email: {invitation.email}")
        self.stdout.write(f"  role: {invitation.role}")
        self.stdout.write(f"  expires_at: {invitation.expires_at.isoformat()}")
        self.stdout.write(f"  token: {raw_token}")
        self.stdout.write(self.style.WARNING("Save the token — it will not be shown again."))
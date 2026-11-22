from django.core.management.base import BaseCommand, CommandError

from apps.tenants.management.utils import print_success, resolve_actor
from apps.tenants.services import accept_invite


class Command(BaseCommand):
    help = "Accept an invitation using its raw token (for testing/rescue)."

    def add_arguments(self, parser):
        parser.add_argument("--actor-email", required=True)
        parser.add_argument("--token", required=True)

    def handle(self, *args, **options):
        try:
            actor = resolve_actor(options["actor_email"])
            membership = accept_invite(actor=actor, raw_token=options["token"])
        except Exception as exc:
            raise CommandError(str(exc))
        print_success(self, {"tenant": membership.tenant.slug, "user": membership.user.email, "role": membership.role, "status": membership.status})
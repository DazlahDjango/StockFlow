from django.core.management.base import BaseCommand

from apps.accounts.management.utils import call, print_ok, resolve_user
from apps.accounts.models.password_history import PasswordHistory
from apps.accounts.services.auth.password import PasswordService


class Command(BaseCommand):
    help = "Set, change, and reset account passwords."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        change = sub.add_parser("change")
        change.add_argument("--email", required=True)
        change.add_argument("--current-password", required=True)
        change.add_argument("--new-password", required=True)

        set_password = sub.add_parser("set")
        set_password.add_argument("--email", required=True)
        set_password.add_argument("--new-password", required=True)
        set_password.add_argument("--actor-email", default="")

        request = sub.add_parser("request-reset")
        request.add_argument("--email", required=True)

        confirm = sub.add_parser("confirm-reset")
        confirm.add_argument("--token", required=True)
        confirm.add_argument("--new-password", required=True)

        history = sub.add_parser("history")
        history.add_argument("--email", required=True)
        history.add_argument("--limit", type=int, default=10)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_change(self, options):
        user = resolve_user(options["email"])
        PasswordService.change_password(user=user, current_password=options["current_password"], new_password=options["new_password"])
        print_ok(self, {"email": user.email, "changed": True})

    def do_set(self, options):
        user = resolve_user(options["email"])
        actor = resolve_user(options["actor_email"]) if options["actor_email"] else user
        PasswordService.set_password(user=user, new_password=options["new_password"], changed_by=actor, reason="admin_reset")
        print_ok(self, {"email": user.email, "changed": True, "changed_by": actor.email})

    def do_request_reset(self, options):
        result = PasswordService.request_reset(email=options["email"])
        payload = {"requested": result["requested"]}
        if result.get("token"):
            payload["token"] = result["token"]
            self.stdout.write(self.style.WARNING("Reset token shown once."))
        print_ok(self, payload)

    def do_confirm_reset(self, options):
        result = PasswordService.confirm_reset(token=options["token"], new_password=options["new_password"])
        print_ok(self, {"reset": result["reset"], "email": result["user"].email})

    def do_history(self, options):
        user = resolve_user(options["email"])
        rows = PasswordHistory.objects.by_user(user).alive().newest_first()[: options["limit"]]
        if not rows:
            self.stdout.write("No password history.")
            return
        for row in rows:
            self.stdout.write(f"{row.created_at.isoformat()}  {row.change_reason}  by={getattr(row.changed_by, 'email', '-')}")

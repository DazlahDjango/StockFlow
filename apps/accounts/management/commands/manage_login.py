from django.core.management.base import BaseCommand

from apps.accounts.management.utils import call, print_ok, resolve_user
from apps.accounts.models.login_attempt import LoginAttempt
from apps.accounts.services.security.lockout import LockoutService
from apps.accounts.services.security.login_attempt import LoginAttemptService


class Command(BaseCommand):
    help = "Inspect login attempts and clear lockouts."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        listing = sub.add_parser("list")
        listing.add_argument("--email", required=True)
        listing.add_argument("--limit", type=int, default=20)

        summary = sub.add_parser("summary")
        summary.add_argument("--email", required=True)

        check = sub.add_parser("check")
        check.add_argument("--email", required=True)

        unlock = sub.add_parser("unlock")
        unlock.add_argument("--email", required=True)

        purge = sub.add_parser("purge")
        purge.add_argument("--retention-days", type=int, default=None)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_list(self, options):
        user = resolve_user(options["email"])
        attempts = LoginAttempt.objects.by_email(user.email).alive().newest_first()[: options["limit"]]
        if not attempts:
            self.stdout.write("No login attempts.")
            return
        for attempt in attempts:
            self.stdout.write(f"{attempt.created_at.isoformat()}  {attempt.result}  ip={attempt.ip_address or '-'}  {attempt.failure_reason}")

    def do_summary(self, options):
        user = resolve_user(options["email"])
        print_ok(self, LoginAttemptService.summarize_for_email(email=user.email))

    def do_check(self, options):
        user = resolve_user(options["email"])
        result = LockoutService.evaluate_user(user=user)
        locked_until = result.get("locked_until")
        print_ok(self, {
            "email": user.email,
            "locked": result.get("locked"),
            "failure_count": result.get("failure_count", ""),
            "locked_until": locked_until.isoformat() if locked_until else "",
            "reason": result.get("reason", ""),
        })

    def do_unlock(self, options):
        user = resolve_user(options["email"])
        print_ok(self, LockoutService.clear(user=user))

    def do_purge(self, options):
        days = options["retention_days"]
        deleted = LockoutService.cleanup(retention_days=days) if days is not None else LoginAttemptService.purge_old()
        print_ok(self, {"deleted": deleted})

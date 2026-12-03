from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.accounts.constants import SessionRevokeReason, SessionStatus
from apps.accounts.management.utils import call, print_ok, resolve_tenant, resolve_user
from apps.accounts.models.session import Session
from apps.accounts.services.auth.session import SessionService


class Command(BaseCommand):
    help = "List and revoke user sessions."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        listing = sub.add_parser("list")
        listing.add_argument("--email", required=True)
        listing.add_argument("--tenant-slug", default="")
        listing.add_argument("--platform", action="store_true")
        listing.add_argument("--active-only", action="store_true")

        revoke = sub.add_parser("revoke")
        revoke.add_argument("--email", required=True)
        revoke.add_argument("--session-id", required=True)
        revoke.add_argument("--tenant-slug", default="")
        revoke.add_argument("--platform", action="store_true")
        revoke.add_argument("--reason", default=SessionRevokeReason.ADMIN_REVOKED, choices=SessionRevokeReason.values)

        revoke_all = sub.add_parser("revoke-all")
        revoke_all.add_argument("--email", required=True)
        revoke_all.add_argument("--tenant-slug", default="")
        revoke_all.add_argument("--platform", action="store_true")
        revoke_all.add_argument("--reason", default=SessionRevokeReason.ADMIN_REVOKED, choices=SessionRevokeReason.values)

        cleanup = sub.add_parser("cleanup-expired")
        cleanup.add_argument("--tenant-slug", default="")
        cleanup.add_argument("--platform", action="store_true")

        idle = sub.add_parser("idle")
        idle.add_argument("--tenant-slug", required=True)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_list(self, options):
        user = resolve_user(options["email"])
        sessions = self._queryset(user, options)
        if options["active_only"]:
            sessions = sessions.active()
        rows = list(sessions.order_by("-issued_at")[:100])
        if not rows:
            self.stdout.write("No sessions.")
            return
        for session in rows:
            self.stdout.write(f"{session.id}  {session.status}  issued={session.issued_at.isoformat()}  last={session.last_activity_at.isoformat()}  ip={session.ip_address or '-'}")

    def do_revoke(self, options):
        user = resolve_user(options["email"])
        tenant = self._tenant(options)
        session = SessionService.revoke_session(user=user, tenant=tenant, session_id=options["session_id"], reason=options["reason"])
        print_ok(self, {"session_id": session.id, "status": session.status, "reason": session.revoke_reason})

    def do_revoke_all(self, options):
        user = resolve_user(options["email"])
        tenant = self._tenant(options)
        count = SessionService.revoke_all(user=user, tenant=tenant, reason=options["reason"])
        print_ok(self, {"email": user.email, "revoked": count})

    def do_cleanup_expired(self, options):
        if options["platform"]:
            count = Session.objects.platform().filter(expires_at__lte=timezone.now(), status=SessionStatus.ACTIVE).update(status=SessionStatus.EXPIRED)
            print_ok(self, {"expired": count, "scope": "platform"})
            return
        tenant = resolve_tenant(options["tenant_slug"])
        count = SessionService.cleanup_expired(tenant=tenant)
        print_ok(self, {"expired": count, "tenant": tenant.slug})

    def do_idle(self, options):
        tenant = resolve_tenant(options["tenant_slug"])
        sessions = SessionService.idle_expired_sessions(tenant=tenant)
        rows = list(sessions.select_related("user")[:100])
        if not rows:
            self.stdout.write("No idle sessions.")
            return
        for session in rows:
            self.stdout.write(f"{session.id}  {session.user.email}  last={session.last_activity_at.isoformat()}")

    def _tenant(self, options):
        if options["platform"]:
            return None
        if not options["tenant_slug"]:
            raise CommandError("Pass --tenant-slug or --platform.")
        return resolve_tenant(options["tenant_slug"])

    def _queryset(self, user, options):
        if options["platform"]:
            return Session.objects.platform().by_user(user)
        if not options["tenant_slug"]:
            raise CommandError("Pass --tenant-slug or --platform.")
        return Session.objects.for_tenant(resolve_tenant(options["tenant_slug"])).by_user(user)

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.constants import UserStatus, UserType
from apps.accounts.management.utils import call, print_ok, resolve_user, resolve_tenant, user_row
from apps.accounts.models.user import User
from apps.accounts.services.registration.user_registration import UserRegistrationService


class Command(BaseCommand):
    help = "Create, inspect, and change account users."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        create = sub.add_parser("create", help="Register a tenant or system user.")
        create.add_argument("--email", required=True)
        create.add_argument("--username", required=True)
        create.add_argument("--password", required=True)
        create.add_argument("--first-name", default="")
        create.add_argument("--last-name", default="")
        create.add_argument("--phone", default="")
        create.add_argument("--user-type", default=UserType.TENANT, choices=UserType.values)

        superadmin = sub.add_parser("create-superadmin", help="Create a platform super admin.")
        superadmin.add_argument("--email", required=True)
        superadmin.add_argument("--username", required=True)
        superadmin.add_argument("--password", required=True)
        superadmin.add_argument("--first-name", default="")
        superadmin.add_argument("--last-name", default="")

        listing = sub.add_parser("list", help="List users.")
        listing.add_argument("--status", choices=UserStatus.values)
        listing.add_argument("--user-type", choices=UserType.values)
        listing.add_argument("--search", default="")
        listing.add_argument("--tenant-slug", default="")
        listing.add_argument("--superadmins", action="store_true")
        listing.add_argument("--limit", type=int, default=50)

        show = sub.add_parser("show")
        show.add_argument("--email", required=True)
        show.add_argument("--include-deleted", action="store_true")

        for name in ("activate", "deactivate", "suspend", "archive", "unlock", "verify-email", "restore", "delete"):
            item = sub.add_parser(name)
            item.add_argument("--email", required=True)

        update = sub.add_parser("update")
        update.add_argument("--email", required=True)
        update.add_argument("--first-name")
        update.add_argument("--last-name")
        update.add_argument("--phone")
        update.add_argument("--username")
        update.add_argument("--user-type", choices=UserType.values)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_create(self, options):
        result = UserRegistrationService.register(
            email=options["email"],
            username=options["username"],
            password=options["password"],
            first_name=options["first_name"],
            last_name=options["last_name"],
            phone_number=options["phone"],
            user_type=options["user_type"],
        )
        print_ok(self, user_row(result["user"]))

    def do_create_superadmin(self, options):
        if User.all_objects.by_email(options["email"]).exists():
            raise CommandError("A user with that email already exists.")
        user = User.objects.create_platform_superadmin(
            options["email"],
            options["password"],
            username=options["username"].strip().lower(),
            first_name=options["first_name"],
            last_name=options["last_name"],
        )
        print_ok(self, user_row(user))

    def do_list(self, options):
        qs = User.objects.all()
        if options["superadmins"]:
            qs = qs.platform_superadmins()
        if options["status"]:
            qs = qs.by_status(options["status"])
        if options["user_type"]:
            qs = qs.by_type(options["user_type"])
        if options["search"]:
            qs = qs.search(options["search"])
        if options["tenant_slug"]:
            qs = qs.for_tenant(resolve_tenant(options["tenant_slug"]))
        users = list(qs.order_by("-created_at")[: options["limit"]])
        if not users:
            self.stdout.write("No users.")
            return
        for user in users:
            self.stdout.write(f"{user.email}  {user.user_type}  {user.status}  active={user.is_active}")

    def do_show(self, options):
        user = resolve_user(options["email"], include_deleted=options["include_deleted"])
        print_ok(self, user_row(user))

    def do_activate(self, options):
        user = resolve_user(options["email"])
        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.save(update_fields=["status", "is_active", "updated_at"])
        print_ok(self, user_row(user))

    def do_deactivate(self, options):
        self._set_status(options["email"], UserStatus.INACTIVE, is_active=False)

    def do_suspend(self, options):
        self._set_status(options["email"], UserStatus.SUSPENDED, is_active=False)

    def do_archive(self, options):
        self._set_status(options["email"], UserStatus.ARCHIVED, is_active=False)

    def do_unlock(self, options):
        user = resolve_user(options["email"])
        user.unlock()
        print_ok(self, {"email": user.email, "status": user.status, "locked_until": user.locked_until})

    def do_verify_email(self, options):
        user = resolve_user(options["email"])
        user.mark_email_verified()
        UserRegistrationService.complete_registration(user=user)
        user.refresh_from_db()
        print_ok(self, user_row(user))

    def do_restore(self, options):
        user = resolve_user(options["email"], include_deleted=True)
        user.restore()
        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.save(update_fields=["status", "is_active", "updated_at"])
        print_ok(self, user_row(user))

    def do_delete(self, options):
        user = resolve_user(options["email"])
        user.soft_delete(by=user)
        print_ok(self, {"email": user.email, "deleted": True})

    def do_update(self, options):
        user = resolve_user(options["email"])
        fields = []
        if options["first_name"] is not None:
            user.first_name = options["first_name"]
            fields.append("first_name")
        if options["last_name"] is not None:
            user.last_name = options["last_name"]
            fields.append("last_name")
        if options["phone"] is not None:
            user.phone_number = options["phone"]
            fields.append("phone_number")
        if options["username"] is not None:
            user.username = options["username"].strip().lower()
            fields.append("username")
        if options["user_type"] is not None:
            user.user_type = options["user_type"]
            fields.append("user_type")
        if not fields:
            raise CommandError("Pass at least one field to update.")
        user.save(update_fields=fields + ["updated_at"])
        print_ok(self, user_row(user))

    def _set_status(self, email, status, *, is_active):
        user = resolve_user(email)
        user.status = status
        user.is_active = is_active
        user.save(update_fields=["status", "is_active", "updated_at"])
        print_ok(self, user_row(user))

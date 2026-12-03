from django.core.management.base import BaseCommand

from apps.accounts.management.utils import call, parse_when, print_ok, resolve_tenant, resolve_user
from apps.accounts.services.auth.api_key import APIKeyService


class Command(BaseCommand):
    help = "Create, list, revoke, and check tenant API keys."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        listing = sub.add_parser("list")
        listing.add_argument("--email", required=True)
        listing.add_argument("--tenant-slug", required=True)

        create = sub.add_parser("create")
        create.add_argument("--email", required=True)
        create.add_argument("--tenant-slug", required=True)
        create.add_argument("--name", required=True)
        create.add_argument("--scopes", default="", help="Comma-separated scopes.")
        create.add_argument("--expires-at", default="", help="ISO datetime.")

        revoke = sub.add_parser("revoke")
        revoke.add_argument("--email", required=True)
        revoke.add_argument("--tenant-slug", required=True)
        revoke.add_argument("--key-id", required=True)

        check = sub.add_parser("authenticate")
        check.add_argument("--tenant-slug", required=True)
        check.add_argument("--raw-key", required=True)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_list(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        keys = APIKeyService.list_keys(user=user, tenant=tenant)
        if not keys:
            self.stdout.write("No API keys.")
            return
        for key in keys:
            self.stdout.write(f"{key.id}  {key.prefix}  {key.name}  {key.status}  scopes={','.join(key.scopes or [])}")

    def do_create(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        scopes = [item.strip() for item in options["scopes"].split(",") if item.strip()]
        result = APIKeyService.create_key(
            user=user,
            tenant=tenant,
            name=options["name"],
            scopes=scopes,
            expires_at=parse_when(options["expires_at"], flag="--expires-at"),
        )
        self.stdout.write(self.style.WARNING("Store this key now. It cannot be shown again."))
        print_ok(self, {"key_id": result["key_id"], "prefix": result["prefix"], "api_key": result["api_key"], "expires_at": result["expires_at"]})

    def do_revoke(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        print_ok(self, APIKeyService.revoke_key(user=user, tenant=tenant, key_id=options["key_id"]))

    def do_authenticate(self, options):
        tenant = resolve_tenant(options["tenant_slug"])
        key = APIKeyService.authenticate(raw_key=options["raw_key"], tenant=tenant)
        print_ok(self, {"key_id": key.id, "prefix": key.prefix, "user": key.user.email, "status": key.status})

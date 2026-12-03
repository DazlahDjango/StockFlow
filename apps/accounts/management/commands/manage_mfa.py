from django.core.management.base import BaseCommand, CommandError

from apps.accounts.management.utils import call, print_ok, resolve_tenant, resolve_user
from apps.accounts.services.auth.mfa import MFAService


class Command(BaseCommand):
    help = "Enroll, confirm, list, and remove MFA devices."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        listing = sub.add_parser("list")
        listing.add_argument("--email", required=True)
        listing.add_argument("--tenant-slug", required=True)

        enroll = sub.add_parser("enroll")
        enroll.add_argument("--email", required=True)
        enroll.add_argument("--tenant-slug", required=True)
        enroll.add_argument("--name", default="Authenticator")

        confirm = sub.add_parser("confirm")
        confirm.add_argument("--email", required=True)
        confirm.add_argument("--tenant-slug", required=True)
        confirm.add_argument("--device-id", required=True)
        confirm.add_argument("--code", required=True)

        disable = sub.add_parser("disable")
        disable.add_argument("--email", required=True)
        disable.add_argument("--tenant-slug", required=True)

        remove = sub.add_parser("remove")
        remove.add_argument("--email", required=True)
        remove.add_argument("--tenant-slug", required=True)
        remove.add_argument("--device-id", required=True)

        regenerate = sub.add_parser("regenerate-backup-codes")
        regenerate.add_argument("--email", required=True)
        regenerate.add_argument("--tenant-slug", required=True)

        verify = sub.add_parser("verify")
        verify.add_argument("--email", required=True)
        verify.add_argument("--code", required=True)
        verify.add_argument("--tenant-slug", default="")

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_list(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        devices = MFAService.list_devices(user=user, tenant=tenant)
        if not devices:
            self.stdout.write("No active MFA devices.")
            return
        for device in devices:
            self.stdout.write(f"{device.id}  {device.mfa_type}  {device.name}  primary={device.is_primary}  confirmed={device.confirmed_at is not None}")

    def do_enroll(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        result = MFAService.enroll_totp(user=user, tenant=tenant, name=options["name"])
        print_ok(self, result)

    def do_confirm(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        result = MFAService.confirm_totp(user=user, tenant=tenant, device_id=options["device_id"], code=options["code"])
        print_ok(self, {"device_id": result["device_id"], "backup_codes": ", ".join(result["backup_codes"])})

    def do_disable(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        print_ok(self, MFAService.disable(user=user, tenant=tenant))

    def do_remove(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        print_ok(self, MFAService.remove_device(user=user, tenant=tenant, device_id=options["device_id"]))

    def do_regenerate_backup_codes(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"])
        result = MFAService.regenerate_backup_codes(user=user, tenant=tenant)
        print_ok(self, {"device_id": result["device_id"], "backup_codes": ", ".join(result["backup_codes"])})

    def do_verify(self, options):
        user = resolve_user(options["email"])
        tenant = resolve_tenant(options["tenant_slug"], required=False)
        if tenant is None and not user.is_platform_operator:
            raise CommandError("--tenant-slug is required.")
        valid = MFAService.verify_code(user=user, tenant=tenant, code=options["code"])
        if not valid:
            raise CommandError("Invalid MFA code.")
        print_ok(self, {"email": user.email, "valid": True})

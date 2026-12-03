from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from apps.accounts.constants import UserType
from apps.accounts.management.utils import call, print_ok, resolve_tenant, resolve_user
from apps.accounts.models.permission import Permission, RolePermission
from apps.accounts.models.role import Role


class Command(BaseCommand):
    help = "Create tenant roles and grant or revoke their permissions."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        listing = sub.add_parser("list")
        listing.add_argument("--tenant-slug", required=True)
        listing.add_argument("--user-type", choices=UserType.values)
        listing.add_argument("--system", action="store_true")

        show = sub.add_parser("show")
        show.add_argument("--tenant-slug", required=True)
        show.add_argument("--code", required=True)

        create = sub.add_parser("create")
        create.add_argument("--tenant-slug", required=True)
        create.add_argument("--code", required=True)
        create.add_argument("--name", required=True)
        create.add_argument("--description", default="")
        create.add_argument("--user-type", default=UserType.TENANT, choices=UserType.values)
        create.add_argument("--system", action="store_true")
        create.add_argument("--default", action="store_true")

        update = sub.add_parser("update")
        update.add_argument("--tenant-slug", required=True)
        update.add_argument("--code", required=True)
        update.add_argument("--name")
        update.add_argument("--description")

        for name in ("activate", "deactivate", "delete"):
            item = sub.add_parser(name)
            item.add_argument("--tenant-slug", required=True)
            item.add_argument("--code", required=True)

        grant = sub.add_parser("grant")
        grant.add_argument("--tenant-slug", required=True)
        grant.add_argument("--code", required=True)
        grant.add_argument("--permission", required=True)
        grant.add_argument("--actor-email", default="")

        revoke = sub.add_parser("revoke")
        revoke.add_argument("--tenant-slug", required=True)
        revoke.add_argument("--code", required=True)
        revoke.add_argument("--permission", required=True)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_list(self, options):
        tenant = resolve_tenant(options["tenant_slug"])
        roles = Role.objects.for_tenant(tenant).alive()
        if options["user_type"]:
            roles = roles.for_user_type(options["user_type"])
        if options["system"]:
            roles = roles.system_roles()
        rows = list(roles.order_by("name"))
        if not rows:
            self.stdout.write("No roles.")
            return
        for role in rows:
            self.stdout.write(f"{role.code}  {role.name}  type={role.user_type}  active={role.is_active}  system={role.is_system}")

    def do_show(self, options):
        role = self._role(options)
        codes = list(role.permissions.filter(is_deleted=False).values_list("code", flat=True))
        print_ok(self, {
            "id": role.id,
            "code": role.code,
            "name": role.name,
            "user_type": role.user_type,
            "is_active": role.is_active,
            "is_system": role.is_system,
            "is_default": role.is_default,
            "permissions": ", ".join(codes) or "-",
        })

    def do_create(self, options):
        tenant = resolve_tenant(options["tenant_slug"])
        if Role.objects.for_tenant(tenant).by_code(options["code"]).alive().exists():
            raise CommandError("That role code already exists for this tenant.")
        role = Role.objects.create(
            tenant=tenant,
            code=options["code"].strip(),
            name=options["name"].strip(),
            description=options["description"],
            user_type=options["user_type"],
            is_system=options["system"],
            is_default=options["default"],
        )
        print_ok(self, {"id": role.id, "code": role.code, "tenant": tenant.slug})

    def do_update(self, options):
        role = self._role(options)
        fields = []
        if options["name"] is not None:
            role.name = options["name"]
            fields.append("name")
        if options["description"] is not None:
            role.description = options["description"]
            fields.append("description")
        if not fields:
            raise CommandError("Pass --name or --description.")
        role.save(update_fields=fields + ["updated_at"])
        print_ok(self, {"code": role.code, "name": role.name})

    def do_activate(self, options):
        self._set_active(options, True)

    def do_deactivate(self, options):
        self._set_active(options, False)

    def do_delete(self, options):
        role = self._role(options)
        role.soft_delete()
        print_ok(self, {"code": role.code, "deleted": True})

    def do_grant(self, options):
        role = self._role(options)
        permission = self._permission(options["permission"], role.tenant)
        actor = resolve_user(options["actor_email"]) if options["actor_email"] else None
        link, created = RolePermission.objects.get_or_create(role=role, permission=permission, defaults={"granted_by": actor})
        print_ok(self, {"role": role.code, "permission": permission.code, "created": created, "link_id": link.id})

    def do_revoke(self, options):
        role = self._role(options)
        permission = self._permission(options["permission"], role.tenant)
        deleted, _ = RolePermission.objects.filter(role=role, permission=permission).delete()
        if not deleted:
            raise CommandError("That permission is not granted to this role.")
        print_ok(self, {"role": role.code, "permission": permission.code, "revoked": True})

    def _role(self, options):
        tenant = resolve_tenant(options["tenant_slug"])
        role = Role.objects.for_tenant(tenant).by_code(options["code"]).alive().first()
        if role is None:
            raise CommandError(f"No role '{options['code']}' on tenant '{tenant.slug}'.")
        return role

    def _permission(self, code, tenant):
        permission = Permission.objects.filter(code=code, is_deleted=False).filter(Q(tenant=tenant) | Q(tenant__isnull=True)).order_by("tenant_id").first()
        if permission is None:
            raise CommandError(f"No permission with code '{code}'.")
        return permission

    def _set_active(self, options, active):
        role = self._role(options)
        role.is_active = active
        role.save(update_fields=["is_active", "updated_at"])
        print_ok(self, {"code": role.code, "is_active": role.is_active})

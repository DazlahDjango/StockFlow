from django.contrib.auth import get_user_model

from apps.tenants.exceptions import TenantNotFound
from apps.tenants.models import Tenant


def resolve_actor(email=None, *, required=True):
    if not email:
        if required:
            raise ValueError("--actor-email is required for this command.")
        return None
    user = get_user_model().objects.filter(email__iexact=email.strip()).first()
    if user is None:
        raise ValueError(f"No user with email '{email}'.")
    return user


def resolve_tenant(slug):
    if not slug:
        raise ValueError("--slug is required.")
    tenant = Tenant.objects.get_by_slug(slug)
    if tenant is None:
        raise TenantNotFound(details={"slug": slug})
    return tenant


def format_row(pairs):
    width = max((len(k) for k, _ in pairs), default=0) + 2
    lines = []
    for key, value in pairs:
        lines.append(f"  {key.ljust(width)} {value}")
    return "\n".join(lines)


def print_success(command, payload):
    from django.core.management.base import BaseCommand
    if not isinstance(command, BaseCommand):
        return
    command.stdout.write(command.style.SUCCESS("OK"))
    for key, value in payload.items():
        command.stdout.write(f"  {key}: {value}")


def print_error(command, message):
    from django.core.management.base import BaseCommand
    if isinstance(command, BaseCommand):
        command.stderr.write(command.style.ERROR(f"ERROR: {message}"))
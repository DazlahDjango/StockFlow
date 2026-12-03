from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_datetime

from apps.accounts.models.user import User
from apps.tenants.models import Tenant


def resolve_user(email, *, include_deleted=False):
    if not email:
        raise CommandError("--email is required.")
    manager = User.all_objects if include_deleted else User.objects
    user = manager.by_email(email.strip()).first()
    if user is None:
        raise CommandError(f"No user with email '{email}'.")
    return user


def resolve_tenant(slug, *, required=True):
    if not slug:
        if required:
            raise CommandError("--tenant-slug is required.")
        return None
    tenant = Tenant.objects.get_by_slug(slug.strip())
    if tenant is None:
        raise CommandError(f"No tenant with slug '{slug}'.")
    return tenant


def parse_when(value, *, flag):
    if not value:
        return None
    parsed = parse_datetime(value)
    if parsed is None:
        raise CommandError(f"{flag} must be an ISO datetime.")
    return parsed


def print_ok(command, payload):
    command.stdout.write(command.style.SUCCESS("OK"))
    for key, value in payload.items():
        command.stdout.write(f"  {key}: {value}")


def call(fn):
    try:
        return fn()
    except CommandError:
        raise
    except Exception as exc:
        message = getattr(exc, "message", None) or str(exc)
        raise CommandError(message)


def user_row(user):
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "user_type": user.user_type,
        "status": user.status,
        "is_active": user.is_active,
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "is_email_verified": user.is_email_verified,
        "is_mfa_enabled": user.is_mfa_enabled,
        "is_platform_superadmin": user.is_platform_superadmin,
    }

import json

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.management.utils import call, print_ok, resolve_user
from apps.accounts.services.profile.preferences import UserPreferencesService
from apps.accounts.services.profile.profile_manager import UserProfileService


PROFILE_FLAGS = (
    "display_name",
    "bio",
    "job_title",
    "department",
    "company_name",
    "website",
    "address_line_1",
    "address_line_2",
    "city",
    "state",
    "postal_code",
    "country",
    "secondary_phone",
    "emergency_contact_name",
    "emergency_contact_phone",
)

PREFERENCE_FLAGS = (
    "language",
    "timezone",
    "theme",
    "date_format",
    "time_format",
    "digest_frequency",
)


class Command(BaseCommand):
    help = "Show and update a user profile and notification preferences."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)

        show = sub.add_parser("show")
        show.add_argument("--email", required=True)

        update = sub.add_parser("update")
        update.add_argument("--email", required=True)
        update.add_argument("--actor-email", default="")
        for flag in PROFILE_FLAGS:
            update.add_argument(f"--{flag.replace('_', '-')}", default=None)

        clear_avatar = sub.add_parser("clear-avatar")
        clear_avatar.add_argument("--email", required=True)

        delete = sub.add_parser("delete")
        delete.add_argument("--email", required=True)
        delete.add_argument("--actor-email", default="")

        prefs = sub.add_parser("preferences")
        prefs.add_argument("--email", required=True)

        prefs_update = sub.add_parser("preferences-update")
        prefs_update.add_argument("--email", required=True)
        prefs_update.add_argument("--actor-email", default="")
        for flag in PREFERENCE_FLAGS:
            prefs_update.add_argument(f"--{flag.replace('_', '-')}")
        prefs_update.add_argument("--channels", default=None, help="Comma-separated notification channels.")
        prefs_update.add_argument("--categories", default=None, help="Comma-separated notification categories.")
        prefs_update.add_argument("--security-alerts", choices=("true", "false"))
        prefs_update.add_argument("--marketing-opt-in", choices=("true", "false"))

        prefs_reset = sub.add_parser("preferences-reset")
        prefs_reset.add_argument("--email", required=True)

    def handle(self, *args, **options):
        action = options["action"].replace("-", "_")
        call(lambda: getattr(self, f"do_{action}")(options))

    def do_show(self, options):
        user = resolve_user(options["email"])
        profile = UserProfileService.get(user=user)
        payload = {"email": user.email}
        for field in PROFILE_FLAGS:
            payload[field] = getattr(profile, field)
        payload["avatar_url"] = profile.avatar_url
        print_ok(self, payload)

    def do_update(self, options):
        user = resolve_user(options["email"])
        actor = resolve_user(options["actor_email"]) if options["actor_email"] else user
        data = {}
        for field in PROFILE_FLAGS:
            value = options.get(field)
            if value is not None:
                data[field] = value
        if not data:
            raise CommandError("Pass at least one profile field.")
        profile = UserProfileService.update(user=user, data=data, updated_by=actor)
        print_ok(self, {"email": user.email, "display_name": profile.display_name, "job_title": profile.job_title})

    def do_clear_avatar(self, options):
        user = resolve_user(options["email"])
        UserProfileService.clear_avatar(user=user)
        print_ok(self, {"email": user.email, "avatar_cleared": True})

    def do_delete(self, options):
        user = resolve_user(options["email"])
        actor = resolve_user(options["actor_email"]) if options["actor_email"] else user
        UserProfileService.delete(user=user, deleted_by=actor)
        print_ok(self, {"email": user.email, "deleted": True})

    def do_preferences(self, options):
        user = resolve_user(options["email"])
        prefs = UserPreferencesService.get(user=user)
        print_ok(self, {
            "email": user.email,
            "language": prefs.language,
            "timezone": prefs.timezone,
            "theme": prefs.theme,
            "date_format": prefs.date_format,
            "time_format": prefs.time_format,
            "channels": ", ".join(prefs.enabled_channels or []),
            "categories": ", ".join(prefs.enabled_categories or []),
            "security_alerts": prefs.security_alerts,
            "marketing_opt_in": prefs.marketing_opt_in,
            "digest_frequency": prefs.digest_frequency,
        })

    def do_preferences_update(self, options):
        user = resolve_user(options["email"])
        actor = resolve_user(options["actor_email"]) if options["actor_email"] else user
        data = {}
        for field in PREFERENCE_FLAGS:
            if options.get(field) is not None:
                data[field] = options[field]
        if options["channels"] is not None:
            data["enabled_channels"] = _split(options["channels"])
        if options["categories"] is not None:
            data["enabled_categories"] = _split(options["categories"])
        if options["security_alerts"] is not None:
            data["security_alerts"] = options["security_alerts"] == "true"
        if options["marketing_opt_in"] is not None:
            data["marketing_opt_in"] = options["marketing_opt_in"] == "true"
        if not data:
            raise CommandError("Pass at least one preference.")
        UserPreferencesService.update(user=user, data=data, updated_by=actor)
        print_ok(self, {"email": user.email, "updated": ", ".join(sorted(data))})

    def do_preferences_reset(self, options):
        user = resolve_user(options["email"])
        UserPreferencesService.reset_to_defaults(user=user)
        print_ok(self, {"email": user.email, "reset": True})


def _split(value):
    text = value.strip()
    if text.startswith("["):
        parsed = json.loads(text)
        if not isinstance(parsed, list):
            raise CommandError("Expected a list.")
        return parsed
    return [item.strip() for item in text.split(",") if item.strip()]

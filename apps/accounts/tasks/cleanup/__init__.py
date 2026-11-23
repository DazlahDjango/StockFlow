from apps.accounts.tasks.cleanup.api_keys import beat_schedule as api_keys_schedule
from apps.accounts.tasks.cleanup.api_keys import cleanup_expired_api_keys
from apps.accounts.tasks.cleanup.audit_events import beat_schedule as audit_schedule
from apps.accounts.tasks.cleanup.audit_events import cleanup_old_audit_events
from apps.accounts.tasks.cleanup.email_verifications import beat_schedule as email_verifications_schedule
from apps.accounts.tasks.cleanup.email_verifications import cleanup_expired_email_verifications
from apps.accounts.tasks.cleanup.login_attempts import beat_schedule as login_attempts_schedule
from apps.accounts.tasks.cleanup.login_attempts import cleanup_old_login_attempts
from apps.accounts.tasks.cleanup.password_resets import beat_schedule as password_resets_schedule
from apps.accounts.tasks.cleanup.password_resets import cleanup_expired_password_resets
from apps.accounts.tasks.cleanup.sessions import beat_schedule as sessions_schedule
from apps.accounts.tasks.cleanup.sessions import cleanup_expired_sessions
from apps.accounts.tasks.cleanup.tokens import beat_schedule as tokens_schedule
from apps.accounts.tasks.cleanup.tokens import cleanup_expired_tokens


def beat_schedule():
    schedule = {}
    schedule.update(sessions_schedule())
    schedule.update(login_attempts_schedule())
    schedule.update(tokens_schedule())
    schedule.update(email_verifications_schedule())
    schedule.update(password_resets_schedule())
    schedule.update(api_keys_schedule())
    schedule.update(audit_schedule())
    return schedule


__all__ = [
    "beat_schedule",
    "cleanup_expired_api_keys",
    "cleanup_expired_email_verifications",
    "cleanup_expired_password_resets",
    "cleanup_expired_sessions",
    "cleanup_expired_tokens",
    "cleanup_old_audit_events",
    "cleanup_old_login_attempts",
]
from apps.accounts.tasks.email.invitations import beat_schedule as invitations_schedule
from apps.accounts.tasks.email.invitations import send_invitation_email
from apps.accounts.tasks.email.password_reset import beat_schedule as password_reset_schedule
from apps.accounts.tasks.email.password_reset import send_password_reset_email
from apps.accounts.tasks.email.security_alerts import beat_schedule as security_alerts_schedule
from apps.accounts.tasks.email.security_alerts import send_security_alert_email
from apps.accounts.tasks.email.verification import beat_schedule as verification_schedule
from apps.accounts.tasks.email.verification import send_verification_email


def beat_schedule():
    schedule = {}
    schedule.update(verification_schedule())
    schedule.update(password_reset_schedule())
    schedule.update(security_alerts_schedule())
    schedule.update(invitations_schedule())
    return schedule


__all__ = [
    "beat_schedule",
    "send_invitation_email",
    "send_password_reset_email",
    "send_security_alert_email",
    "send_verification_email",
]
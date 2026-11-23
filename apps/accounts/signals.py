from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.accounts.constants import SessionRevokeReason, SessionStatus, UserStatus
from apps.accounts.models.preferences import UserPreferences
from apps.accounts.models.profile import UserProfile
from apps.accounts.models.session import Session
from apps.accounts.models.user import User


@receiver(post_save, sender=User)
def ensure_user_related_records(sender, instance, created, **kwargs):
    if not created:
        return
    UserProfile.objects.get_or_create(user=instance)
    UserPreferences.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def revoke_sessions_on_inactivation(sender, instance, created, **kwargs):
    if created:
        return
    if instance.is_active and instance.status not in (UserStatus.SUSPENDED, UserStatus.ARCHIVED, UserStatus.LOCKED):
        return
    Session.all_objects.filter(user=instance, status=SessionStatus.ACTIVE).update(status=SessionStatus.REVOKED, revoke_reason=SessionRevokeReason.SECURITY_EVENT, revoked_at=timezone.now(), updated_at=timezone.now())
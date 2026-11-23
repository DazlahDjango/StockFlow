import hashlib
import secrets

from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.exceptions import InvitationAlreadyAcceptedError, InvitationAlreadyRevokedError, InvitationEmailMismatchError, InvitationExpiredError, InvitationNotFoundError, TenantContextMissingError
from apps.accounts.validators import validate_email


class InvitationService:
    INVITATION_TOKEN_MAX_AGE = 60 * 60 * 24 * 7

    @staticmethod
    @transaction.atomic
    def issue(*, tenant, email, role_id=None, invited_by=None, metadata=None):
        if tenant is None:
            raise TenantContextMissingError()
        cleaned_email = validate_email(email)
        from apps.tenants.models.invitation import TenantInvitation
        raw_token = secrets.token_urlsafe(48)
        token_hash = InvitationService._hash(raw_token)
        invitation = TenantInvitation.objects.create(tenant=tenant, email=cleaned_email, token_hash=token_hash, role_id=role_id, invited_by=invited_by, expires_at=timezone.now() + timezone.timedelta(seconds=InvitationService.INVITATION_TOKEN_MAX_AGE), metadata=metadata or {})
        return {"invitation": invitation, "token": raw_token, "expires_at": invitation.expires_at}

    @staticmethod
    @transaction.atomic
    def accept(*, token, email, tenant=None):
        if tenant is None:
            raise TenantContextMissingError()
        token_hash = InvitationService._hash(token or "")
        from apps.tenants.models.invitation import TenantInvitation
        invitation = TenantInvitation.objects.for_tenant(tenant).by_token_hash(token_hash).first()
        if invitation is None:
            raise InvitationNotFoundError()
        if invitation.status == VerificationStatus.VERIFIED:
            raise InvitationAlreadyAcceptedError()
        if invitation.status == VerificationStatus.REVOKED:
            raise InvitationAlreadyRevokedError()
        if invitation.expires_at <= timezone.now():
            invitation.status = VerificationStatus.EXPIRED
            invitation.save(update_fields=["status", "updated_at"])
            raise InvitationExpiredError()
        if invitation.email.lower() != (email or "").strip().lower():
            raise InvitationEmailMismatchError()
        return {"invitation": invitation, "tenant": tenant}

    @staticmethod
    @transaction.atomic
    def mark_accepted(*, invitation, user):
        from apps.tenants.services.membership import MembershipService
        MembershipService.create_membership(tenant=invitation.tenant, user=user, role_id=invitation.role_id, invited_by=invitation.invited_by)
        invitation.status = VerificationStatus.VERIFIED
        invitation.accepted_at = timezone.now()
        invitation.save(update_fields=["status", "accepted_at", "updated_at"])
        return invitation

    @staticmethod
    @transaction.atomic
    def revoke(*, tenant, invitation_id):
        if tenant is None:
            raise TenantContextMissingError()
        from apps.tenants.models.invitation import TenantInvitation
        invitation = TenantInvitation.objects.for_tenant(tenant).filter(pk=invitation_id).first()
        if invitation is None:
            raise InvitationNotFoundError()
        if invitation.status == VerificationStatus.VERIFIED:
            raise InvitationAlreadyAcceptedError()
        invitation.status = VerificationStatus.REVOKED
        invitation.save(update_fields=["status", "updated_at"])
        return invitation

    @staticmethod
    def _hash(token):
        return hashlib.sha256(token.encode("utf-8")).hexdigest()
import hashlib
import secrets

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone

from apps.accounts.exceptions import InvitationAlreadyAcceptedError, InvitationAlreadyRevokedError, InvitationEmailMismatchError, InvitationExpiredError, InvitationNotFoundError, RoleNotFoundError, TenantContextMissingError
from apps.accounts.validators import validate_email
from apps.tenants.constants import InvitationStatus, MembershipStatus


class InvitationService:
    INVITATION_TOKEN_MAX_AGE = 60 * 60 * 24 * 7

    @staticmethod
    @transaction.atomic
    def issue(*, tenant, email, role_id=None, invited_by=None):
        if tenant is None:
            raise TenantContextMissingError()
        cleaned_email = validate_email(email)
        role = InvitationService._resolve_role(tenant=tenant, role_id=role_id)
        from apps.tenants.models.invitation import TenantInvitation
        raw_token = secrets.token_urlsafe(48)
        token_hash = InvitationService._hash(raw_token)
        invitation = TenantInvitation.objects.create(
            tenant=tenant,
            email=cleaned_email,
            token_hash=token_hash,
            role=role.code,
            invited_by=invited_by,
            expires_at=timezone.now() + timezone.timedelta(seconds=InvitationService.INVITATION_TOKEN_MAX_AGE),
        )
        return {"invitation": invitation, "token": raw_token, "expires_at": invitation.expires_at}

    @staticmethod
    def accept(*, token, email, tenant=None):
        if tenant is None:
            raise TenantContextMissingError()
        token_hash = InvitationService._hash(token or "")
        from apps.tenants.models.invitation import TenantInvitation
        expired = False
        with transaction.atomic():
            invitation = TenantInvitation.objects.for_tenant(tenant).select_for_update().for_token_hash(token_hash).first()
            if invitation is None:
                raise InvitationNotFoundError()
            if invitation.status == InvitationStatus.ACCEPTED:
                raise InvitationAlreadyAcceptedError()
            if invitation.status == InvitationStatus.REVOKED:
                raise InvitationAlreadyRevokedError()
            if invitation.status == InvitationStatus.EXPIRED or invitation.expires_at <= timezone.now():
                if invitation.status != InvitationStatus.EXPIRED:
                    invitation.mark_expired()
                expired = True
            elif invitation.email.lower() != (email or "").strip().lower():
                raise InvitationEmailMismatchError()
        if expired:
            raise InvitationExpiredError()
        return {"invitation": invitation, "tenant": tenant}

    @staticmethod
    def mark_accepted(*, invitation, user):
        from apps.tenants.models import TenantInvitation, TenantMembership

        expired = False
        with transaction.atomic():
            current = TenantInvitation.objects.select_for_update().filter(
                pk=invitation.pk,
                tenant_id=invitation.tenant_id,
            ).first()
            if current is None:
                raise InvitationNotFoundError()
            if current.email.lower() != (user.email or "").strip().lower():
                raise InvitationEmailMismatchError()
            if current.status == InvitationStatus.ACCEPTED:
                raise InvitationAlreadyAcceptedError()
            if current.status == InvitationStatus.REVOKED:
                raise InvitationAlreadyRevokedError()
            now = timezone.now()
            if current.status == InvitationStatus.EXPIRED or current.expires_at <= now:
                if current.status != InvitationStatus.EXPIRED:
                    current.mark_expired()
                expired = True
            elif current.status != InvitationStatus.PENDING:
                raise InvitationExpiredError()
            else:
                from apps.accounts.models import Role

                if not Role.objects.for_tenant(current.tenant).by_code(current.role).active().alive().exists():
                    raise RoleNotFoundError()
                TenantMembership.objects.create_membership(
                    tenant=current.tenant,
                    user=user,
                    role=current.role,
                    status=MembershipStatus.ACTIVE,
                    is_active=True,
                    invited_by=current.invited_by,
                    invited_at=current.created_at,
                    accepted_at=now,
                )
                current.status = InvitationStatus.ACCEPTED
                current.accepted_at = now
                current.accepted_by = user
                current.updated_by = user
                current.save(update_fields=["status", "accepted_at", "accepted_by", "updated_by", "updated_at"])
        if expired:
            raise InvitationExpiredError()
        return current

    @staticmethod
    @transaction.atomic
    def revoke(*, tenant, invitation_id):
        if tenant is None:
            raise TenantContextMissingError()
        from apps.tenants.models.invitation import TenantInvitation
        try:
            normalized_id = TenantInvitation._meta.pk.to_python(invitation_id)
        except (DjangoValidationError, TypeError, ValueError):
            raise InvitationNotFoundError() from None
        invitation = TenantInvitation.objects.for_tenant(tenant).select_for_update().filter(pk=normalized_id).first()
        if invitation is None:
            raise InvitationNotFoundError()
        if invitation.status == InvitationStatus.ACCEPTED:
            raise InvitationAlreadyAcceptedError()
        if invitation.status == InvitationStatus.REVOKED:
            raise InvitationAlreadyRevokedError()
        invitation.revoke()
        return invitation

    @staticmethod
    def _resolve_role(*, tenant, role_id):
        from apps.accounts.models import Role

        roles = Role.objects.for_tenant(tenant).active().alive()
        if role_id is None:
            role = roles.default_roles().first()
        else:
            try:
                normalized_id = Role._meta.pk.to_python(role_id)
            except (DjangoValidationError, TypeError, ValueError):
                raise RoleNotFoundError() from None
            role = roles.filter(pk=normalized_id).first()
        if role is None:
            raise RoleNotFoundError()
        return role

    @staticmethod
    def role_id_for(invitation):
        from apps.accounts.models import Role

        return (
            Role.objects.for_tenant(invitation.tenant)
            .by_code(invitation.role)
            .active()
            .alive()
            .values_list("pk", flat=True)
            .first()
        )

    @staticmethod
    def _hash(token):
        return hashlib.sha256(token.encode("utf-8")).hexdigest()
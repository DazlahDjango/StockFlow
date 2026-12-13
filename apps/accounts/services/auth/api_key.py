import hashlib
import secrets

from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import API_KEY_MAX_ACTIVE_PER_USER, API_KEY_PREFIX_LENGTH, APIKeyStatus
from apps.accounts.exceptions import APIKeyExpiredError, APIKeyInvalidError, APIKeyLimitExceededError, APIKeyNotFoundError, APIKeyRevokedError, TenantContextMissingError
from apps.accounts.models.api_key import APIKey


class APIKeyService:
    @staticmethod
    @transaction.atomic
    def create_key(*, user, tenant, name, scopes=None, expires_at=None):
        if tenant is None:
            raise TenantContextMissingError()
        user = type(user).objects.select_for_update().get(pk=user.pk)
        active_count = APIKey.objects.for_tenant(tenant).by_user(user).active().alive().count()
        if active_count >= API_KEY_MAX_ACTIVE_PER_USER:
            raise APIKeyLimitExceededError()
        raw_key = secrets.token_urlsafe(48)
        prefix = raw_key[:API_KEY_PREFIX_LENGTH]
        key_hash = APIKeyService._hash(raw_key)
        key = APIKey.objects.create(tenant=tenant, user=user, name=name, prefix=prefix, key_hash=key_hash, scopes=scopes or [], expires_at=expires_at)
        return {"api_key": raw_key, "prefix": prefix, "key_id": str(key.id), "expires_at": key.expires_at}

    @staticmethod
    def authenticate(*, raw_key, tenant):
        if tenant is None:
            raise TenantContextMissingError()
        if not raw_key:
            raise APIKeyInvalidError()
        key_hash = APIKeyService._hash(raw_key)
        key = APIKey.objects.for_tenant(tenant).by_key_hash(key_hash).alive().first()
        if key is None:
            raise APIKeyInvalidError()
        if key.status == APIKeyStatus.REVOKED:
            raise APIKeyRevokedError()
        if key.expires_at is not None and key.expires_at <= timezone.now():
            key.status = APIKeyStatus.EXPIRED
            key.save(update_fields=["status", "updated_at"])
            raise APIKeyExpiredError()
        if not key.is_usable:
            raise APIKeyInvalidError()
        return key

    @staticmethod
    @transaction.atomic
    def revoke_key(*, user, tenant, key_id):
        if tenant is None:
            raise TenantContextMissingError()
        key = APIKey.objects.for_tenant(tenant).by_user(user).filter(pk=key_id).first()
        if key is None:
            raise APIKeyNotFoundError()
        key.revoke()
        return {"revoked": True, "key_id": str(key.id)}

    @staticmethod
    def list_keys(*, user, tenant):
        if tenant is None:
            raise TenantContextMissingError()
        return APIKey.objects.for_tenant(tenant).by_user(user).alive().order_by("-created_at")

    @staticmethod
    @transaction.atomic
    def mark_used(*, key, ip=None):
        key.mark_used(ip=ip)
        return key

    @staticmethod
    def _hash(raw_key):
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
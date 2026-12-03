import base64
import hashlib
import hmac
import secrets

import pyotp
from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import MFA_BACKUP_CODE_COUNT, MFA_BACKUP_CODE_LENGTH, MFA_TOTP_ISSUER, MFAType, UserStatus
from apps.accounts.exceptions import MFAAlreadyEnabledError, MFADeviceNotFoundError, MFAInvalidError, MFANotEnabledError, TenantContextMissingError
from apps.accounts.models.mfa import MFADevice
from apps.accounts.models.user import User


class MFAService:
    @staticmethod
    @transaction.atomic
    def enroll_totp(*, user, tenant, name="Authenticator"):
        if tenant is None:
            raise TenantContextMissingError()
        if user.is_mfa_enabled:
            raise MFAAlreadyEnabledError()
        secret = pyotp.random_base32()
        device = MFADevice.objects.create(tenant=tenant, user=user, mfa_type=MFAType.TOTP, name=name, totp_secret=secret, is_primary=True)
        provisioning_uri = pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name=MFA_TOTP_ISSUER)
        return {"device_id": str(device.id), "secret": secret, "provisioning_uri": provisioning_uri}

    @staticmethod
    @transaction.atomic
    def confirm_totp(*, user, tenant, device_id, code):
        if tenant is None:
            raise TenantContextMissingError()
        device = MFADevice.objects.for_tenant(tenant).by_user(user).filter(pk=device_id).first()
        if device is None or device.mfa_type != MFAType.TOTP:
            raise MFADeviceNotFoundError()
        totp = pyotp.TOTP(device.totp_secret)
        if not totp.verify(code, valid_window=1):
            raise MFAInvalidError()
        device.confirm()
        backup_codes = MFAService._generate_backup_codes(count=MFA_BACKUP_CODE_COUNT)
        backup_device = MFADevice.objects.create(tenant=tenant, user=user, mfa_type=MFAType.BACKUP_CODES, name="Backup Codes", backup_codes=[MFAService._hash_backup_code(c) for c in backup_codes], is_primary=False)
        backup_device.confirm()
        user.is_mfa_enabled = True
        user.save(update_fields=["is_mfa_enabled", "updated_at"])
        return {"device_id": str(device.id), "backup_codes": backup_codes}

    @staticmethod
    @transaction.atomic
    def disable(*, user, tenant, password_confirmed=True):
        if tenant is None:
            raise TenantContextMissingError()
        if not user.is_mfa_enabled:
            raise MFANotEnabledError()
        devices = MFADevice.objects.for_tenant(tenant).by_user(user).active()
        for device in devices:
            device.deactivate()
        user.is_mfa_enabled = False
        user.save(update_fields=["is_mfa_enabled", "updated_at"])
        return {"disabled": True, "devices_deactivated": devices.count()}

    @staticmethod
    def verify_code(*, user, tenant, code):
        if not user.is_mfa_enabled:
            return True
        if tenant is None:
            from apps.accounts.access.platform import is_platform_operator
            if not is_platform_operator(user):
                raise TenantContextMissingError()
            devices = MFADevice.objects.by_user(user).active().confirmed()
        else:
            devices = MFADevice.objects.for_tenant(tenant).by_user(user).active().confirmed()
        for device in devices:
            if device.mfa_type == MFAType.TOTP and device.totp_secret:
                if pyotp.TOTP(device.totp_secret).verify(code, valid_window=1):
                    device.mark_used()
                    return True
            if device.mfa_type == MFAType.BACKUP_CODES and device.backup_codes:
                if MFAService._consume_backup_code(device=device, code=code):
                    device.mark_used()
                    return True
        return False

    @staticmethod
    def list_devices(*, user, tenant):
        if tenant is None:
            raise TenantContextMissingError()
        return MFADevice.objects.for_tenant(tenant).by_user(user).active().order_by("-is_primary", "-created_at")

    @staticmethod
    @transaction.atomic
    def remove_device(*, user, tenant, device_id):
        if tenant is None:
            raise TenantContextMissingError()
        device = MFADevice.objects.for_tenant(tenant).by_user(user).filter(pk=device_id).first()
        if device is None:
            raise MFADeviceNotFoundError()
        device.deactivate()
        remaining = MFADevice.objects.for_tenant(tenant).by_user(user).active().exclude(pk=device_id).filter(mfa_type=MFAType.TOTP).exists()
        if not remaining:
            user.is_mfa_enabled = False
            user.save(update_fields=["is_mfa_enabled", "updated_at"])
        return {"removed": True, "mfa_enabled": user.is_mfa_enabled}

    @staticmethod
    def regenerate_backup_codes(*, user, tenant):
        if tenant is None:
            raise TenantContextMissingError()
        if not user.is_mfa_enabled:
            raise MFANotEnabledError()
        MFADevice.objects.for_tenant(tenant).by_user(user).by_type(MFAType.BACKUP_CODES).update(is_active=False)
        codes = MFAService._generate_backup_codes(count=MFA_BACKUP_CODE_COUNT)
        device = MFADevice.objects.create(tenant=tenant, user=user, mfa_type=MFAType.BACKUP_CODES, name="Backup Codes", backup_codes=[MFAService._hash_backup_code(c) for c in codes])
        device.confirm()
        return {"backup_codes": codes, "device_id": str(device.id)}

    @staticmethod
    def _generate_backup_codes(*, count):
        return [secrets.token_hex(MFA_BACKUP_CODE_LENGTH // 2).upper() for _ in range(count)]

    @staticmethod
    def _hash_backup_code(code):
        return hashlib.sha256(code.encode("utf-8")).hexdigest()

    @staticmethod
    def _consume_backup_code(*, device, code):
        hashed = MFAService._hash_backup_code(code)
        codes = list(device.backup_codes or [])
        if hashed not in codes:
            return False
        codes.remove(hashed)
        device.backup_codes = codes
        device.save(update_fields=["backup_codes", "updated_at"])
        return True
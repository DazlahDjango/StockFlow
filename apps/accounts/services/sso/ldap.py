from django.db import transaction

from apps.accounts.constants import UserStatus
from apps.accounts.exceptions import AuthenticationError, ValidationError
from apps.accounts.models.user import User
from apps.accounts.validators import validate_email


class LDAPService:
    @staticmethod
    def _connection():
        from django_auth_ldap.backend import LDAPBackend
        return LDAPBackend()

    @staticmethod
    def _directory_attributes(user):
        ldap_user = getattr(user, "ldap_user", None)
        if ldap_user is None:
            return {}
        return {k: getattr(ldap_user, k, None) for k in ("dn", "uid", "mail", "cn", "sn", "givenName")}

    @staticmethod
    @transaction.atomic
    def authenticate(*, username, password):
        if not username or not password:
            raise ValidationError(message="Username and password are required.", code="ldap_missing_credentials")
        backend = LDAPService._connection()
        user = backend.authenticate(request=None, username=username, password=password)
        if user is None:
            raise AuthenticationError(message="LDAP authentication failed.", code="ldap_authentication_failed")
        if user.status in (UserStatus.SUSPENDED, UserStatus.ARCHIVED) or not user.is_active:
            raise AuthenticationError(message="Account is not active.", code="ldap_account_inactive")
        return {"user": user, "directory": LDAPService._directory_attributes(user)}

    @staticmethod
    def find_by_email(*, email):
        cleaned = validate_email(email)
        return User.objects.by_email(cleaned).first()
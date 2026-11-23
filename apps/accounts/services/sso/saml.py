import base64
import zlib

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from lxml import etree
from onelogin.saml2.auth import OneLogin_Saml2_Auth
from onelogin.saml2.settings import OneLogin_Saml2_Settings

from apps.accounts.constants import UserStatus
from apps.accounts.exceptions import AuthenticationError, ValidationError
from apps.accounts.models.user import User
from apps.accounts.validators import validate_email


class SAMLService:
    STATE_TTL = 300

    @staticmethod
    def _settings():
        config = getattr(settings, "SAML_SETTINGS", None)
        if not config:
            raise ValidationError(message="SAML is not configured.", code="saml_unconfigured")
        return OneLogin_Saml2_Settings(config, sp_validation_only=True)

    @staticmethod
    def build_login_url(*, request_data, relay_state=None):
        auth = OneLogin_Saml2_Auth(request_data, old_settings=SAMLService._settings().get_sp_settings())
        return auth.login(return_to=relay_state)

    @staticmethod
    def _parse_response(raw_response):
        try:
            xml = base64.b64decode(raw_response)
            try:
                xml = zlib.decompress(xml, -15)
            except zlib.error:
                pass
            return etree.fromstring(xml)
        except Exception as exc:
            raise AuthenticationError(message="Invalid SAML response.", code="saml_invalid_response", details={"reason": str(exc)})

    @staticmethod
    def _extract_attributes(root):
        attributes = {}
        for attr in root.iter("{urn:oasis:names:tc:SAML:2.0:assertion}Attribute"):
            name = attr.get("Name")
            values = [v.text for v in attr.iter("{urn:oasis:names:tc:SAML:2.0:assertion}AttributeValue") if v.text]
            if name and values:
                attributes[name] = values
        return attributes

    @staticmethod
    @transaction.atomic
    def authenticate(*, request_data, raw_response):
        auth = OneLogin_Saml2_Auth(request_data, old_settings=SAMLService._settings().get_sp_settings())
        auth.process_response()
        errors = auth.get_errors()
        if errors or not auth.is_authenticated():
            raise AuthenticationError(message="SAML authentication failed.", code="saml_authentication_failed", details={"errors": errors})
        attributes = auth.get_attributes() or {}
        email = None
        for key in ("email", "mail", "Email", "urn:oid:0.9.2342.19200300.100.1.3"):
            if key in attributes and attributes[key]:
                email = attributes[key][0]
                break
        if not email:
            raise AuthenticationError(message="SAML assertion did not include an email.", code="saml_missing_email")
        cleaned = validate_email(email)
        user = User.objects.by_email(cleaned).first()
        if user is None:
            raise AuthenticationError(message="No account is associated with this SAML identity.", code="saml_no_account")
        if user.status in (UserStatus.SUSPENDED, UserStatus.ARCHIVED) or not user.is_active:
            raise AuthenticationError(message="Account is not active.", code="saml_account_inactive")
        return {"user": user, "name_id": auth.get_nameid(), "attributes": attributes}

    @staticmethod
    def build_logout_url(*, request_data, return_to=None):
        auth = OneLogin_Saml2_Auth(request_data, old_settings=SAMLService._settings().get_sp_settings())
        return auth.logout(return_to=return_to)
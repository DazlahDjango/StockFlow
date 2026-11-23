import secrets
import urllib.parse

import requests
from django.conf import settings
from django.core.cache import cache
from django.db import transaction

from apps.accounts.constants import SSOProvider, UserStatus
from apps.accounts.exceptions import AuthenticationError, ValidationError
from apps.accounts.models.user import User
from apps.accounts.validators import validate_email


class OAuthService:
    STATE_TTL = 300
    PROVIDER_ENDPOINTS = {
        SSOProvider.GOOGLE: {
            "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
            "token": "https://oauth2.googleapis.com/token",
            "userinfo": "https://openidconnect.googleapis.com/v1/userinfo",
            "scope": "openid email profile",
        },
        SSOProvider.MICROSOFT: {
            "authorize": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
            "token": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
            "userinfo": "https://graph.microsoft.com/oidc/userinfo",
            "scope": "openid email profile",
        },
        SSOProvider.GITHUB: {
            "authorize": "https://github.com/login/oauth/authorize",
            "token": "https://github.com/login/oauth/access_token",
            "userinfo": "https://api.github.com/user",
            "scope": "read:user user:email",
        },
    }

    @staticmethod
    def _provider_config(provider):
        if provider not in OAuthService.PROVIDER_ENDPOINTS:
            raise ValidationError(message="Unsupported OAuth provider.", code="unsupported_oauth_provider")
        config = OAuthService.PROVIDER_ENDPOINTS[provider]
        client_id = getattr(settings, f"{provider.upper()}_OAUTH_CLIENT_ID", None)
        client_secret = getattr(settings, f"{provider.upper()}_OAUTH_CLIENT_SECRET", None)
        redirect_uri = getattr(settings, f"{provider.upper()}_OAUTH_REDIRECT_URI", None)
        if not client_id or not client_secret or not redirect_uri:
            raise ValidationError(message="OAuth provider is not configured.", code="oauth_provider_unconfigured")
        return {**config, "client_id": client_id, "client_secret": client_secret, "redirect_uri": redirect_uri}

    @staticmethod
    def build_authorize_url(*, provider):
        config = OAuthService._provider_config(provider)
        state = secrets.token_urlsafe(32)
        cache.set(f"oauth_state:{state}", {"provider": provider}, timeout=OAuthService.STATE_TTL)
        query = {
            "client_id": config["client_id"],
            "redirect_uri": config["redirect_uri"],
            "response_type": "code",
            "scope": config["scope"],
            "state": state,
        }
        return f"{config['authorize']}?{urllib.parse.urlencode(query)}"

    @staticmethod
    def _validate_state(state):
        payload = cache.get(f"oauth_state:{state}") if state else None
        if not payload:
            raise AuthenticationError(message="Invalid or expired OAuth state.", code="oauth_invalid_state")
        cache.delete(f"oauth_state:{state}")
        return payload

    @staticmethod
    def _exchange_code(*, provider, code):
        config = OAuthService._provider_config(provider)
        response = requests.post(config["token"], data={"client_id": config["client_id"], "client_secret": config["client_secret"], "code": code, "redirect_uri": config["redirect_uri"], "grant_type": "authorization_code"}, headers={"Accept": "application/json"}, timeout=15)
        if response.status_code != 200:
            raise AuthenticationError(message="OAuth token exchange failed.", code="oauth_token_exchange_failed")
        payload = response.json()
        token = payload.get("access_token")
        if not token:
            raise AuthenticationError(message="OAuth provider did not return an access token.", code="oauth_missing_access_token")
        return token

    @staticmethod
    def _fetch_userinfo(*, provider, access_token):
        config = OAuthService._provider_config(provider)
        response = requests.get(config["userinfo"], headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"}, timeout=15)
        if response.status_code != 200:
            raise AuthenticationError(message="OAuth userinfo request failed.", code="oauth_userinfo_failed")
        payload = response.json()
        email = payload.get("email")
        if not email and provider == SSOProvider.GITHUB:
            emails = requests.get("https://api.github.com/user/emails", headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"}, timeout=15).json()
            primary = next((e for e in emails if e.get("primary") and e.get("verified")), None)
            email = primary["email"] if primary else None
        if not email:
            raise AuthenticationError(message="OAuth provider did not return an email.", code="oauth_missing_email")
        return {"email": validate_email(email), "name": payload.get("name") or payload.get("login") or "", "provider_id": str(payload.get("sub") or payload.get("id") or "")}

    @staticmethod
    @transaction.atomic
    def authenticate(*, provider, code, state):
        OAuthService._validate_state(state)
        access_token = OAuthService._exchange_code(provider=provider, code=code)
        info = OAuthService._fetch_userinfo(provider=provider, access_token=access_token)
        user = User.objects.by_email(info["email"]).first()
        if user is None:
            raise AuthenticationError(message="No account is associated with this identity.", code="oauth_no_account")
        if user.status in (UserStatus.SUSPENDED, UserStatus.ARCHIVED) or not user.is_active:
            raise AuthenticationError(message="Account is not active.", code="oauth_account_inactive")
        return {"user": user, "provider": provider, "provider_id": info["provider_id"]}
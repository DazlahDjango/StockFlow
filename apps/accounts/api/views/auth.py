from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.serializers.auth import LoginSerializer, LogoutSerializer, MFALoginVerifySerializer, RefreshTokenSerializer
from apps.accounts.api.serializers.session import SessionSerializer
from apps.accounts.api.serializers.user import UserSerializer
from apps.accounts.api.throttles import LoginIpThrottle, LoginThrottle, MFAVerifyThrottle
from apps.accounts.exceptions import TenantContextMissingError
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.auth.authentication import AuthenticationService
from apps.accounts.services.auth.jwt import JWTService
from apps.accounts.services.auth.session import SessionService


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle, LoginIpThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = AuthenticationService.login(
            email=data["email"],
            password=data["password"],
            tenant=tenant,
            ip_address=request.client_ip,
            user_agent=request.client_user_agent,
            device_id=data.get("device_id", ""),
        )
        if result["mfa_required"]:
            AccountAuditService.login_failed(email=data["email"], reason="mfa_required_pending", tenant=tenant, request=request)
            return Response({"success": True, "data": {"mfa_required": True, "mfa_token": result["mfa_token"]}}, status=status.HTTP_200_OK)
        AccountAuditService.login_succeeded(actor=result["user"], tenant=tenant, session=result["session"], request=request)
        return Response({"success": True, "data": {"mfa_required": False, "tokens": result["tokens"], "session": SessionSerializer(result["session"]).data, "user": UserSerializer(result["user"], context={"actor": result["user"]}).data}}, status=status.HTTP_200_OK)


class MFALoginVerifyView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [MFAVerifyThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = MFALoginVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = AuthenticationService.verify_mfa(
            mfa_token=data["mfa_token"],
            code=data["code"],
            tenant=tenant,
            ip_address=request.client_ip,
            user_agent=request.client_user_agent,
            device_id=data.get("device_id", ""),
        )
        AccountAuditService.mfa_verified(actor=result["user"], tenant=tenant, request=request)
        AccountAuditService.login_succeeded(actor=result["user"], tenant=tenant, session=result["session"], request=request)
        return Response({"success": True, "data": {"tokens": result["tokens"], "session": SessionSerializer(result["session"]).data, "user": UserSerializer(result["user"], context={"actor": result["user"]}).data}}, status=status.HTTP_200_OK)


class LogoutView(APIView):
    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        actor = request.actor
        session_id = getattr(request, "session_id", "")
        if serializer.validated_data.get("all_sessions"):
            revoked_count = SessionService.revoke_all(user=request.user, tenant=tenant, reason="user_revoked")
            JWTService.revoke_all_user_sessions(user=request.user, tenant=tenant)
            AccountAuditService.logout_all(actor=request.user, tenant=tenant, revoked_count=revoked_count, request=request)
            return Response({"success": True, "data": {"logged_out": True, "revoked_sessions": revoked_count}}, status=status.HTTP_200_OK)
        if session_id:
            session = SessionService.get_session(user=request.user, tenant=tenant, session_id=session_id)
            result = AuthenticationService.logout(user=request.user, session_id=session_id, tenant=tenant)
            if result.get("logged_out") and session is not None:
                AccountAuditService.logout(actor=request.user, tenant=tenant, session=session, request=request)
        return Response({"success": True, "data": {"logged_out": True}}, status=status.HTTP_200_OK)


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = JWTService.refresh_tokens(refresh_token=serializer.validated_data["refresh"], tenant=tenant)
        return Response({"success": True, "data": {"tokens": tokens}}, status=status.HTTP_200_OK)


class LockoutCheckView(APIView):
    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        if not (request.actor and (request.actor.is_tenant_admin or request.actor.is_platform_admin)):
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="Administrator privileges required to inspect lockout state.")
        from apps.accounts.api.serializers.auth import LockoutCheckSerializer
        serializer = LockoutCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AuthenticationService.check_lockout(email=serializer.validated_data["email"], tenant=tenant)
        return Response({"success": True, "data": result}, status=status.HTTP_200_OK)
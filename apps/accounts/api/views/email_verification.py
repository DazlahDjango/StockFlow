from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.exceptions import EmailVerificationResendTooSoonError
from apps.accounts.api.serializers.email_verification import EmailVerificationConfirmSerializer, EmailVerificationResendSerializer
from apps.accounts.api.throttles import EmailVerificationResendThrottle
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.registration.email_verification import EmailVerificationService


class EmailVerificationConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        serializer = EmailVerificationConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = EmailVerificationService.confirm(
            token=serializer.validated_data["token"],
            ip_address=getattr(request, "client_ip", ""),
            user_agent=getattr(request, "client_user_agent", ""),
        )
        user = result["user"]
        AccountAuditService.email_verified(actor=user, request=request)
        return Response({"success": True, "data": {"verified": True, "user_id": str(user.id)}}, status=status.HTTP_200_OK)


class EmailVerificationResendView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [EmailVerificationResendThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        from apps.accounts.tasks.email.verification import send_verification_email
        from apps.accounts.exceptions import EmailVerificationResendTooSoonError
        serializer = EmailVerificationResendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        try:
            result = EmailVerificationService.issue(
                email=email,
                ip_address=getattr(request, "client_ip", ""),
                user_agent=getattr(request, "client_user_agent", ""),
            )
        except EmailVerificationResendTooSoonError:
            result = {"sent": True}
        if result.get("token") and result.get("verification_id") and result.get("user") is not None:
            from django.db import transaction as db_transaction
            db_transaction.on_commit(lambda: send_verification_email.delay(str(result["user"].id), str(result["verification_id"]), result["token"]))
        return Response({"success": True, "data": {"sent": True}}, status=status.HTTP_200_OK)
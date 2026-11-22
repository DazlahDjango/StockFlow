from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.tenants.access.policies import list_actions_for_role
from apps.tenants.api.permissions import IsTenantMember
from apps.tenants.api.serializers.context_serializers import ContextReadSerializer


class ContextView(APIView):
    permission_classes = [IsAuthenticated, IsTenantMember]

    def get(self, request):
        permissions = list_actions_for_role(request.tenant_membership.role)
        data = {"tenant": request.tenant, "membership": request.tenant_membership, "permissions": permissions}
        return Response({"data": ContextReadSerializer(data).data})

def _action_list_for(role):
    from apps.tenants.access.policies import allowed_roles_for_action, policy_for
    from apps.tenants.access.policies import _ACTION_ROLE_MATRIX
    return [action for action in _ACTION_ROLE_MATRIX if role in allowed_roles_for_action(action)]
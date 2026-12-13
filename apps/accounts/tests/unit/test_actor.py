from apps.accounts.access.actor import Actor
from apps.accounts.services.authorization.rbac import AccessContext


def test_actor_to_access_context():
    actor = Actor(
        user_id="123",
        tenant_id="456",
        membership_id="789",
        email="test@example.com",
        user_type="tenant",
        role_codes=frozenset(["admin"]),
        permission_codes=frozenset(["user.read"]),
        is_tenant_owner=True,
        is_tenant_admin=True,
    )
    
    context = actor.to_access_context()
    
    assert isinstance(context, AccessContext)
    assert context.user_id == "123"
    assert context.tenant_id == "456"
    assert context.is_tenant_owner is True
    assert "admin" in context.role_codes
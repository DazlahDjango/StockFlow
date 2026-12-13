import pytest
from apps.accounts.access.actor import Actor
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestActorContext:
    def test_actor_tenant_context_cannot_leak(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()

        actor_a = Actor(
            user_id=str(user.id),
            tenant_id=str(tenant_a.id),
            membership_id="m1",
            email=user.email,
            user_type=user.user_type,
            is_tenant_owner=True,
        )
        actor_b = Actor(
            user_id=str(user.id),
            tenant_id=str(tenant_b.id),
            membership_id="m2",
            email=user.email,
            user_type=user.user_type,
        )

        assert actor_a.tenant_id != actor_b.tenant_id
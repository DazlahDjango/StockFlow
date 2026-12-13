import pytest
from django.test import TransactionTestCase
from concurrent.futures import ThreadPoolExecutor

from apps.accounts.constants import API_KEY_MAX_ACTIVE_PER_USER
from apps.accounts.exceptions import APIKeyLimitExceededError
from apps.accounts.services.auth.api_key import APIKeyService
from apps.accounts.tests.factories import UserFactory
from apps.tenants.tests.factories import TenantFactory

pytestmark = pytest.mark.concurrency


class TestAPIKeyCreationRace(TransactionTestCase):
    def test_concurrent_creation_respects_limit(self):
        tenant = TenantFactory()
        user = UserFactory()

        def create(_):
            try:
                return APIKeyService.create_key(user=user, tenant=tenant, name="k")
            except APIKeyLimitExceededError:
                return None

        with ThreadPoolExecutor(max_workers=API_KEY_MAX_ACTIVE_PER_USER + 3) as pool:
            results = list(pool.map(create, range(API_KEY_MAX_ACTIVE_PER_USER + 3)))

        successful = [r for r in results if r is not None]
        assert len(successful) <= API_KEY_MAX_ACTIVE_PER_USER
import pytest
from django.db import transaction

from apps.common.exceptions import BusinessRuleViolation
from apps.tenants.constants import QuotaKey
from apps.tenants.exceptions import QuotaExceeded
from apps.tenants.models import TenantQuota
from apps.tenants.services import check_quota, decrement_quota, enforce_quota, require_quota


@pytest.mark.django_db
def test_check_quota_returns_true_when_within_limit(tenant):
    assert check_quota(tenant=tenant, key=QuotaKey.USERS) is True


@pytest.mark.django_db
def test_check_quota_returns_false_when_exceeded(tenant):
    quota = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS)
    quota.used = quota.limit
    quota.save(update_fields=["used"])
    assert check_quota(tenant=tenant, key=QuotaKey.USERS) is False


@pytest.mark.django_db
def test_require_quota_raises_when_exceeded(tenant):
    quota = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS)
    quota.used = quota.limit
    quota.save(update_fields=["used"])
    with pytest.raises(QuotaExceeded):
        require_quota(tenant=tenant, key=QuotaKey.USERS)


@pytest.mark.django_db
def test_enforce_quota_increments(tenant):
    quota_before = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used
    enforce_quota(tenant=tenant, key=QuotaKey.USERS)
    assert TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used == quota_before + 1


@pytest.mark.django_db
def test_enforce_quota_raises_when_exceeded(tenant):
    quota = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS)
    quota.used = quota.limit
    quota.save(update_fields=["used"])
    with pytest.raises(QuotaExceeded):
        enforce_quota(tenant=tenant, key=QuotaKey.USERS)


@pytest.mark.django_db
def test_enforce_quota_negative_delta_rejected(tenant):
    with pytest.raises(BusinessRuleViolation):
        enforce_quota(tenant=tenant, key=QuotaKey.USERS, delta=-1)


@pytest.mark.django_db
def test_decrement_quota_reduces(tenant):
    quota = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS)
    quota.used = 5
    quota.save(update_fields=["used"])
    decrement_quota(tenant=tenant, key=QuotaKey.USERS, delta=2)
    assert TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used == 3


@pytest.mark.django_db
def test_decrement_quota_clamps_at_zero(tenant):
    quota = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS)
    quota.used = 1
    quota.save(update_fields=["used"])
    decrement_quota(tenant=tenant, key=QuotaKey.USERS, delta=5)
    assert TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used == 0


@pytest.mark.django_db
def test_check_quota_returns_true_for_unconfigured_key(tenant):
    assert check_quota(tenant=tenant, key="nonexistent") is True


# ─── concurrency ──────────────────────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
def test_enforce_quota_concurrent_safe(tenant):
    from concurrent.futures import ThreadPoolExecutor
    from django.db import connections, transaction

    quota = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS)
    quota.limit = 1
    quota.used = 0
    quota.save(update_fields=["limit", "used"])

    results = []

    def try_enforce():
        try:
            with transaction.atomic():
                enforce_quota(tenant=tenant, key=QuotaKey.USERS)
                results.append("ok")
        except QuotaExceeded:
            results.append("exceeded")
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(try_enforce) for _ in range(2)]
        for f in futures:
            f.result()

    assert results.count("ok") == 1
    assert results.count("exceeded") == 1
    assert TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used == 1
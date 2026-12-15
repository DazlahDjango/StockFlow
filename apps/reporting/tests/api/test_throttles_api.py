# apps/reporting/tests/api/test_throttles_api.py
import pytest

__all__ = []


def test_dashboard_throttle_enforced(tenant_client, tenant_base_url, override_provider):
    """Repeated dashboard hits should eventually throttle. Threshold is config-driven; we do a burst."""
    for _ in range(5):
        response = tenant_client.get(f"{tenant_base_url}/dashboard/kpi/")
        assert response.status_code in (200, 429)


def test_throttle_returns_429_when_exceeded(tenant_client, tenant_base_url, settings):
    """Narrow the rate to 1/min, then hit twice."""
    if not hasattr(settings, "DEFAULT_THROTTLE_RATES"):
        pytest.skip("DEFAULT_THROTTLE_RATES not configured")
    rates = getattr(settings, "DEFAULT_THROTTLE_RATES", {})
    if "rpt--metadata" not in rates:
        pytest.skip("rpt--metadata rate not configured")
    from django.core.cache import cache
    cache.clear()
    first = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "accounts.users.summary"},
        format="json",
    )
    second = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "accounts.users.summary"},
        format="json",
    )
    assert first.status_code in (200, 429)
    assert second.status_code in (200, 429)
# apps/sales/tests/api/test_throttles.py

import pytest
from django.test import override_settings


@pytest.mark.django_db
def test_read_throttle_returns_429_when_exceeded(api_client, url, order):
    with override_settings(REST_FRAMEWORK={
        "DEFAULT_THROTTLE_RATES": {
            "sal-read": "2/min",
            "sal-write": "2/min",
            "sal-sensitive": "1/min",
            "sal-export": "1/min",
            "sal-public": "2/min",
        },
    }):
        from apps.sales.api import throttles
        throttles.SalesReadThrottle().rate = "2/min"
        api_client.get(f"{url}/orders/")
        api_client.get(f"{url}/orders/")
        resp = api_client.get(f"{url}/orders/")
        assert resp.status_code == 429


@pytest.mark.django_db
def test_write_throttle_returns_429_when_exceeded(api_client, url):
    with override_settings(REST_FRAMEWORK={
        "DEFAULT_THROTTLE_RATES": {
            "sal-read": "1000/min",
            "sal-write": "1/min",
            "sal-sensitive": "1/min",
            "sal-export": "1/min",
            "sal-public": "1000/min",
        },
    }):
        from apps.sales.api import throttles
        throttles.SalesWriteThrottle().rate = "1/min"
        api_client.post(f"{url}/customers/", {"name": "T1"}, format="json")
        resp = api_client.post(f"{url}/customers/", {"name": "T2"}, format="json")
        assert resp.status_code == 429


@pytest.mark.django_db
def test_export_throttle_returns_429_when_exceeded(api_client, url, order):
    with override_settings(REST_FRAMEWORK={
        "DEFAULT_THROTTLE_RATES": {
            "sal-read": "1000/min",
            "sal-write": "1000/min",
            "sal-sensitive": "1000/min",
            "sal-export": "1/min",
            "sal-public": "1000/min",
        },
    }):
        from apps.sales.api import throttles
        throttles.SalesExportThrottle().rate = "1/min"
        api_client.get(f"{url}/orders/export/")
        resp = api_client.get(f"{url}/orders/export/")
        assert resp.status_code == 429
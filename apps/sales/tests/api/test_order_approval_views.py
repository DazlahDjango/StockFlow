# apps/sales/tests/api/test_order_approval_views.py

import pytest


@pytest.mark.django_db
def test_pending_returns_empty(api_client, url):
    resp = api_client.get(f"{url}/order-approval/pending/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_submit_action(api_client, url, order_with_lines):
    resp = api_client.post(f"{url}/order-approval/{order_with_lines.pk}/submit/", {}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "pending_approval"


@pytest.mark.django_db
def test_approve_action(api_client, url, order_with_lines):
    api_client.post(f"{url}/order-approval/{order_with_lines.pk}/submit/", {}, format="json")
    resp = api_client.post(f"{url}/order-approval/{order_with_lines.pk}/approve/", {"notes": "ok"}, format="json")
    assert resp.status_code == 200
    assert resp.data["approval_status"] == "approved"


@pytest.mark.django_db
def test_reject_action_requires_reason(api_client, url, order_with_lines):
    api_client.post(f"{url}/order-approval/{order_with_lines.pk}/submit/", {}, format="json")
    resp = api_client.post(f"{url}/order-approval/{order_with_lines.pk}/reject/", {"action": "reject"}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_escalate_action(api_client, url, order_with_lines):
    api_client.post(f"{url}/order-approval/{order_with_lines.pk}/submit/", {}, format="json")
    resp = api_client.post(f"{url}/order-approval/{order_with_lines.pk}/escalate/", {"reason": "cfo"}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_withdraw_action(api_client, url, order_with_lines):
    api_client.post(f"{url}/order-approval/{order_with_lines.pk}/submit/", {}, format="json")
    resp = api_client.post(f"{url}/order-approval/{order_with_lines.pk}/withdraw/", {"reason": "changed"}, format="json")
    assert resp.status_code == 200
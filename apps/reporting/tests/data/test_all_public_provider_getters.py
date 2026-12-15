from datetime import date, timedelta
from decimal import Decimal
from importlib import import_module
from inspect import Parameter, signature
from types import SimpleNamespace

from django.db.models import QuerySet
from django.utils import timezone

from apps.reporting.services.data import _common


PROVIDER_MODULES = (
    "accounts",
    "catalog",
    "inventory",
    "procurement",
    "reporting",
    "sales",
    "suppliers",
    "tenants",
    "warehouse",
)


def _materialize(value):
    if isinstance(value, QuerySet):
        return [_materialize(item) for item in value]
    if isinstance(value, dict):
        return {key: _materialize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return type(value)(_materialize(item) for item in value)
    return value


def _assert_contains(provider, getter_name, scope, record):
    result = getattr(provider, getter_name)(scope)
    assert record.pk in {item.pk for item in result}


def test_every_public_getter_evaluates_and_reads_representative_records(
    data_scope, data_user, data_other_user, provider_records
):
    required_arguments = {
        "accounts": {
            "get_sessions_by_user": {"user_id": data_user.pk},
            "get_api_keys_by_user": {"user_id": data_user.pk},
            "get_audit_events_for_user": {"user_id": data_user.pk},
            "get_audit_events_for_target": {
                "target_type": "accounts.user",
                "target_id": str(data_user.pk),
            },
        },
        "procurement": {
            "get_approvals_for_request": {
                "request_id": provider_records["purchase_request"].pk
            },
            "get_approvals_for_order": {
                "order_id": provider_records["purchase_order"].pk
            },
            "get_approvals_for_target": {
                "target_type": "purchase_order",
                "target_id": str(provider_records["purchase_order"].pk),
            },
            "get_approvals_assigned_to": {"user_id": data_user.pk},
            "get_approvals_by_required_role": {"role": "tenant_admin"},
            "get_sequences_for_scope": {"scope_type": "purchase_order"},
        },
        "sales": {
            "get_sales_audit_for_order": {
                "order_id": provider_records["sales_order"].pk
            },
            "get_sales_audit_for_customer": {
                "customer_id": provider_records["sales"]["customer"].pk
            },
        },
        "warehouse": {
            "get_assignments_for_user": {"user_id": data_user.pk},
            "get_warehouse_audit_events_for_target": {
                "target_type": "warehouse.warehouse",
                "target_id": str(provider_records["warehouse"]["location"].warehouse_id),
            },
        },
    }

    failures = []
    getter_count = 0
    for module_name in PROVIDER_MODULES:
        provider = import_module(f"apps.reporting.services.data.{module_name}")
        for getter_name in provider.__all__:
            getter = getattr(provider, getter_name)
            assert callable(getter), f"{module_name}.{getter_name} is not callable"
            getter_count += 1
            kwargs = required_arguments.get(module_name, {}).get(getter_name, {})
            required = {
                parameter.name
                for parameter in signature(getter).parameters.values()
                if parameter.default is Parameter.empty
                and parameter.kind
                in (Parameter.POSITIONAL_OR_KEYWORD, Parameter.KEYWORD_ONLY)
                and parameter.name != "scope"
            }
            if required - kwargs.keys():
                failures.append(
                    f"{module_name}.{getter_name}: missing test arguments "
                    f"{sorted(required - kwargs.keys())}"
                )
                continue
            try:
                _materialize(getter(data_scope, **kwargs))
            except Exception as exc:
                failures.append(
                    f"{module_name}.{getter_name}: {type(exc).__name__}: {exc}"
                )

    assert getter_count >= 500
    assert not failures, "\n".join(failures)

    contracts = (
        ("accounts", "get_sessions", provider_records["accounts"]["session"]),
        (
            "accounts",
            "get_login_attempts",
            provider_records["accounts"]["login_attempt"],
        ),
        ("accounts", "get_api_keys", provider_records["accounts"]["api_key"]),
        ("accounts", "get_roles", provider_records["accounts"]["role"]),
        ("accounts", "get_permissions", provider_records["accounts"]["permission"]),
        (
            "accounts",
            "get_password_reset_requests",
            provider_records["accounts"]["password_reset"],
        ),
        (
            "accounts",
            "get_email_verifications",
            provider_records["accounts"]["email_verification"],
        ),
        ("catalog", "get_uoms", provider_records["catalog"]["uom"]),
        ("catalog", "get_attributes", provider_records["catalog"]["attribute"]),
        ("catalog", "get_variants", provider_records["catalog"]["variant"]),
        ("catalog", "get_images", provider_records["catalog"]["image"]),
        ("inventory", "get_movements", provider_records["inventory"]["movement"]),
        (
            "inventory",
            "get_reservations",
            provider_records["inventory"]["reservation"],
        ),
        ("inventory", "get_transfers", provider_records["inventory"]["transfer"]),
        (
            "inventory",
            "get_adjustments",
            provider_records["inventory"]["adjustment"],
        ),
        ("inventory", "get_counts", provider_records["inventory"]["count"]),
        ("inventory", "get_reasons", provider_records["inventory"]["reason"]),
        ("inventory", "get_references", provider_records["inventory"]["reference"]),
        (
            "procurement",
            "get_purchase_requests",
            provider_records["purchase_request"],
        ),
        (
            "procurement",
            "get_purchase_request_lines",
            provider_records["procurement"]["request_line"],
        ),
        (
            "procurement",
            "get_purchase_orders",
            provider_records["purchase_order"],
        ),
        (
            "procurement",
            "get_purchase_order_lines",
            provider_records["procurement"]["order_line"],
        ),
        (
            "procurement",
            "get_goods_receipts",
            provider_records["procurement"]["receipt"],
        ),
        (
            "procurement",
            "get_posted_goods_receipts",
            provider_records["procurement"]["receipt"],
        ),
        (
            "procurement",
            "get_goods_receipt_lines",
            provider_records["procurement"]["receipt_line"],
        ),
        (
            "procurement",
            "get_approvals",
            provider_records["procurement"]["approval"],
        ),
        (
            "procurement",
            "get_sequences",
            provider_records["procurement"]["sequence"],
        ),
        (
            "procurement",
            "get_supplier_references",
            provider_records["procurement"]["supplier_reference"],
        ),
        ("sales", "get_orders", provider_records["sales"]["order"]),
        ("sales", "get_reservations", provider_records["sales"]["reservation"]),
        ("sales", "get_fulfilments", provider_records["sales"]["fulfilment"]),
        ("sales", "get_dispatches", provider_records["sales"]["dispatch"]),
        ("sales", "get_returns", provider_records["sales"]["return"]),
        ("sales", "get_customers", provider_records["sales"]["customer"]),
        ("sales", "get_policies", provider_records["sales"]["policy"]),
        (
            "suppliers",
            "get_contacts",
            provider_records["suppliers"]["contact"],
        ),
        (
            "suppliers",
            "get_addresses",
            provider_records["suppliers"]["address"],
        ),
        (
            "suppliers",
            "get_documents",
            provider_records["suppliers"]["document"],
        ),
        (
            "suppliers",
            "get_categories",
            provider_records["suppliers"]["category"],
        ),
        (
            "suppliers",
            "get_bank_accounts",
            provider_records["suppliers"]["bank_account"],
        ),
        ("suppliers", "get_notes", provider_records["suppliers"]["note"]),
        (
            "suppliers",
            "get_settings",
            provider_records["suppliers"]["setting"],
        ),
        ("suppliers", "get_quotas", provider_records["suppliers"]["quota"]),
        ("tenants", "get_invitations", provider_records["tenants"]["invitation"]),
        ("tenants", "get_domains", provider_records["tenants"]["domain"]),
        ("tenants", "get_quotas", provider_records["tenants"]["quota"]),
        (
            "warehouse",
            "get_locations",
            provider_records["warehouse"]["location"],
        ),
        (
            "warehouse",
            "get_assignments",
            provider_records["warehouse"]["assignment"],
        ),
        (
            "warehouse",
            "get_capacities",
            provider_records["warehouse"]["warehouse_capacity"],
        ),
        (
            "warehouse",
            "get_capacities",
            provider_records["warehouse"]["location_capacity"],
        ),
        (
            "warehouse",
            "get_warehouse_level_capacities",
            provider_records["warehouse"]["warehouse_capacity"],
        ),
        (
            "warehouse",
            "get_location_level_capacities",
            provider_records["warehouse"]["location_capacity"],
        ),
        (
            "reporting",
            "get_daily_stock_snapshots",
            provider_records["reporting"]["daily_stock"],
        ),
        (
            "reporting",
            "get_daily_movement_aggregates",
            provider_records["reporting"]["daily_movement"],
        ),
        (
            "reporting",
            "get_daily_sales_aggregates",
            provider_records["reporting"]["daily_sales"],
        ),
        (
            "reporting",
            "get_daily_procurement_aggregates",
            provider_records["reporting"]["daily_procurement"],
        ),
        (
            "reporting",
            "get_daily_supplier_aggregates",
            provider_records["reporting"]["daily_supplier"],
        ),
        (
            "reporting",
            "get_daily_warehouse_aggregates",
            provider_records["reporting"]["daily_warehouse"],
        ),
        (
            "reporting",
            "get_stock_aggregates",
            provider_records["reporting"]["stock"],
        ),
        (
            "reporting",
            "get_movement_aggregates",
            provider_records["reporting"]["movement"],
        ),
        (
            "reporting",
            "get_sales_aggregates",
            provider_records["reporting"]["sales"],
        ),
        (
            "reporting",
            "get_procurement_aggregates",
            provider_records["reporting"]["procurement"],
        ),
        (
            "reporting",
            "get_supplier_aggregates",
            provider_records["reporting"]["supplier"],
        ),
        (
            "reporting",
            "get_warehouse_aggregates",
            provider_records["reporting"]["warehouse"],
        ),
        (
            "reporting",
            "get_activity_feed_entries",
            provider_records["reporting"]["activity"],
        ),
        (
            "reporting",
            "get_audit_activity_entries",
            provider_records["reporting"]["audit_activity"],
        ),
        (
            "reporting",
            "get_export_jobs",
            provider_records["reporting"]["export_job"],
        ),
        (
            "reporting",
            "get_saved_report_definitions",
            provider_records["reporting"]["saved_report"],
        ),
        (
            "reporting",
            "get_report_runs",
            provider_records["reporting"]["report_run"],
        ),
    )
    for module_name, getter_name, record in contracts:
        provider = import_module(f"apps.reporting.services.data.{module_name}")
        _assert_contains(provider, getter_name, data_scope, record)

    warehouse_provider = import_module("apps.reporting.services.data.warehouse")
    strategy_breakdown = warehouse_provider.get_settings_by_code_strategy(data_scope)
    assert strategy_breakdown
    assert all("location_code_strategy" in row for row in strategy_breakdown)
    capacity_summary = warehouse_provider.get_capacities_summary(data_scope)
    assert capacity_summary["warehouse_level"] == 1
    assert capacity_summary["location_level"] == 1
    assert capacity_summary["enabled"] == 2
    assert warehouse_provider.get_capacities(data_scope, location_level=False) == [
        provider_records["warehouse"]["warehouse_capacity"]
    ]
    assert warehouse_provider.get_capacities(data_scope, location_level=True) == [
        provider_records["warehouse"]["location_capacity"]
    ]

    from apps.accounts.constants import LoginAttemptResult
    from apps.accounts.models import LoginAttempt

    other_attempt = LoginAttempt.objects.create(
        user=data_other_user,
        email=data_other_user.email,
        result=LoginAttemptResult.INVALID_CREDENTIALS,
        ip_address="192.0.2.11",
    )
    login_attempts = import_module("apps.reporting.services.data.accounts").get_login_attempts(
        data_scope
    )
    assert provider_records["accounts"]["login_attempt"] in login_attempts
    assert other_attempt not in login_attempts

    procurement_provider = import_module(
        "apps.reporting.services.data.procurement"
    )
    assert procurement_provider.get_purchase_order_lines_by_product(data_scope)[0][
        "total_value"
    ] == Decimal("1000")
    assert procurement_provider.get_top_ordered_products(data_scope)[0][
        "total_value"
    ] == Decimal("1000")
    assert procurement_provider.get_outstanding_quantity_by_product(data_scope)[0][
        "total_outstanding"
    ] == Decimal("10")
    assert Decimal(
        procurement_provider.get_goods_receipts_summary(data_scope)["total_quantity"]
    ) == Decimal("5")
    assert procurement_provider.get_purchase_orders_value_trend(data_scope)[0][
        "total_value"
    ] == Decimal("1000")
    assert procurement_provider.get_product_procurement_frequency(data_scope)[0][
        "total_quantity"
    ] == Decimal("10")
    assert procurement_provider.get_warehouse_throughput(data_scope)[0][
        "total_quantity"
    ] == Decimal("5")
    assert procurement_provider.get_outstanding_quantity_summary(data_scope) == {
        "lines": 1,
        "total_outstanding": "10.0000",
    }


def test_shared_data_helpers_cover_scope_and_date_edges(
    data_tenant, data_warehouse, data_stock_balance
):
    from apps.inventory.models import StockBalance

    start_date = date(2025, 1, 1)
    end_date = date(2025, 1, 3)
    bounded_scope = SimpleNamespace(
        start_date=start_date,
        end_date=end_date,
        timezone_name="Asia/Tokyo",
    )
    start, end = _common.date_bounds(bounded_scope)
    assert start.date() == start_date
    assert end.date() == date(2025, 1, 4)
    assert start.utcoffset() == timedelta(hours=9)
    assert end - start == timedelta(days=3)

    before = timezone.now()
    rolling_start, rolling_end = _common.date_bounds(
        SimpleNamespace(timezone_name="UTC"), days=2
    )
    after = timezone.now()
    assert before <= rolling_end <= after
    assert rolling_end - rolling_start == timedelta(days=2)

    assert _common.tenant_or_none(SimpleNamespace(tenant=data_tenant)) is data_tenant
    assert _common.tenant_or_none(SimpleNamespace()) is None
    assert _common.decimal_str(None) == "0"
    assert _common.decimal_str(Decimal("12.50")) == "12.50"
    assert _common.decimal_str(0.1) == "0.1"

    all_balances = StockBalance.objects.all()
    scoped = _common.apply_warehouse_ids(
        all_balances, SimpleNamespace(warehouse_ids=[data_warehouse.pk])
    )
    assert list(scoped.values_list("pk", flat=True)) == [data_stock_balance.pk]
    assert not _common.apply_warehouse_ids(
        all_balances, SimpleNamespace(warehouse_ids=[])
    ).exists()

    empty_scope = SimpleNamespace(tenant=None, warehouse_ids=None)
    accounts_provider = import_module("apps.reporting.services.data.accounts")
    warehouse_provider = import_module("apps.reporting.services.data.warehouse")
    assert not accounts_provider.get_login_attempts(empty_scope).exists()
    assert not warehouse_provider.get_warehouse_level_capacities(empty_scope).exists()
    assert warehouse_provider.get_capacities(empty_scope) == []
    assert warehouse_provider.get_capacities_summary(empty_scope) == {
        "warehouse_level": 0,
        "location_level": 0,
        "enabled": 0,
        "disabled": 0,
    }

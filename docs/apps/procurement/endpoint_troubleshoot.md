# Procurement endpoint troubleshooting

This document records the failures found when running the procurement endpoint
tests and the fixes applied. The original run collected 69 tests and reported
failures across approvals, purchase requests, purchase orders, receipts,
sequences, and supplier references. Most failures shared route configuration
problems; the remaining failures exposed validation and state-transition
issues.

## URL dispatch passed an unexpected tenant argument

Tenant-scoped routes include `tenant_slug`, while procurement handlers accept
only resource identifiers such as `order_id` or `receipt_id`. Django REST
Framework passes every captured URL argument to the handler, causing errors
such as:

```text
TypeError: ApprovalListView.get() got an unexpected keyword argument 'tenant_slug'
```

Added `ProcurementAPIView`, following the existing catalog, sales, supplier,
and warehouse view-base pattern. It removes the URL-only `tenant_slug` before
dispatching to the handler. Tenant middleware still uses the original request
path to establish `request.tenant`; procurement views continue to scope data
using that tenant context.

All procurement API views now inherit from this base instead of directly from
DRF's `APIView`.

## Detail routes used UUID converters for integer primary keys

Procurement models use Django's automatically generated integer primary keys,
but detail routes used `<uuid:...>` converters. Requests containing actual
record IDs therefore did not match a route and returned 404 before reaching
the view.

Changed the request, order, receipt, approval, sequence, and supplier-reference
detail routes to use `<int:...>` converters. This fixes detail and action URLs
such as `.../orders/23/approve/` and `.../receipts/5/post/`.

## Create serializers required values supplied by the service

Purchase request, purchase order, and goods receipt creation services generate
their own reference numbers. Their serializers nevertheless treated
`reference` as mandatory. Nested line serializers also required their parent
foreign key (`purchase_request`, `purchase_order`, or `goods_receipt`), even
though the service assigns that relationship when it creates each line.

Made parent references optional in the top-level serializers and marked the
nested parent relationships read-only. Clients can still supply an optional
reference; otherwise the service issues one. This also keeps client input from
overriding the parent relationship on a nested line.

## Approval list and decision validation

The approval list called a nonexistent queryset method, `order_by_step()`;
the implemented method is `ordered_by_step()`. The filter code also read
`form.cleaned_data` before the filter form had been validated, causing a
500 response when query parameters were present.

The view now uses `ordered_by_step()`, validates the `ApprovalFilter`, and
returns its filtered queryset. Invalid filter values are reported through DRF
validation instead of raising an attribute error.

Approval decisions now pass through `ApprovalDecisionInputSerializer`. An
unsupported decision is rejected as invalid request data before the service
is called, rather than becoming an approval conflict.

## Validation errors returned as server errors

Cancellation and rejection reason validators raise Django's
`django.core.exceptions.ValidationError`. The common API exception handler
handled DRF validation errors but not Django validation errors, allowing
invalid reasons to escape as 500 errors.

The common handler now converts Django validation errors into the standard
validation response envelope with HTTP 400. Existing procurement domain
validation errors continue to use their registered status mapping, including
HTTP 422 where appropriate.

## Sequence activation was overwritten

The sequence PATCH view called `set_sequence_active()`, which locks and updates
a fresh model instance, then saved the original stale instance. That second
save restored the previous `is_active` value.

The view now saves other supplied sequence fields first, then uses the
instance returned by `set_sequence_active()` for the response. The activation
service remains responsible for the audited, locked state update.

## Receipt and order workflow preconditions

Receipt posting requires its purchase order to be approved or partially
received. Several endpoint tests attempted to post receipts linked to draft
orders, so posting was correctly denied and later assertions were checking
the wrong state.

The post, repeated-post, cancel-posted, and reverse-posted endpoint tests now
submit and approve the purchase order before posting the receipt. This makes
the test setup follow the actual receiving workflow; the service's state
checks were not weakened.

Purchase-order closing is now allowed only for approved, partially received,
or fully received orders. Draft, submitted, rejected, cancelled, and already
closed orders cannot be closed.

## Cross-tenant detail requests

With the test client's bearer token bound to one tenant, requesting another
tenant's URL is rejected by tenant-access middleware with HTTP 401 before the
procurement view runs. The tests previously allowed only 403 or 404.

The cross-tenant tests now accept 401, 403, or 404 as denial outcomes. This
does not permit access: the tenant boundary remains enforced before the
resource lookup.

## Test results and commands

Endpoint suite:

```powershell
py -m pytest apps\procurement\tests\test_endpoints -q
```

Result: **69 passed**.

Related approval, purchase-order, and goods-receipt service tests:

```powershell
py -m pytest apps\procurement\tests\test_services\test_approval_services.py apps\procurement\tests\test_services\test_purchase_order_services.py apps\procurement\tests\test_services\test_goods_receipt_services.py -q
```

Result: **51 passed**.

`manage.py check` reported no issues, and `git diff --check` passed. The full
procurement test suite was not run during this endpoint fix.

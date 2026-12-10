# Sales application

The sales app manages the customer-facing order lifecycle in StockFlow:
customer records, sales orders and lines, inventory availability and
reservations, fulfillment, dispatch, returns, and sales reporting. Its
services are tenant-scoped and integrate with the catalog, warehouse,
inventory, accounts, and audit applications.

## Capabilities

- **Customers and contacts:** create and manage customers and their contact
  records, validate customer status, and enforce tenant boundaries.
- **Sales orders:** create draft orders, validate customer, warehouse, product,
  variant, and unit-of-measure references, calculate line and order totals,
  manage order lines, and support idempotent creation.
- **Approval and cancellation:** apply approval thresholds and order-state
  rules; process cancellation requests and release reservations as appropriate.
- **Availability and reservations:** read stock availability, apply
  backorder/reservation policies, create or release sales reservations, and
  synchronize linked inventory reservations.
- **Fulfillment and dispatch:** move reserved order quantities through picking
  and packing, post inventory issues on dispatch, commit the reservations, and
  reverse posted stock movements when a dispatch is cancelled or fails.
- **Returns:** validate return eligibility, reason, quantity, and window;
  request and approve returns; receive and inspect goods; then restock or
  write off returned quantities.
- **Policies, notes, and audit:** manage tenant sales policies and order notes,
  and record significant sales lifecycle events.
- **Reporting:** provide scoped sales, customer, dispatch, return, and aging
  summaries through read selectors.
- **Background work:** process expirations, state reconciliation,
  notifications, and retention cleanup through Celery tasks and management
  commands.

## Main code areas

| Area | Responsibility |
| --- | --- |
| `api/` | DRF routers, viewsets, serializers, filters, permissions, pagination, and throttles |
| `access/` | Sales actor, policy assertions, tenant scoping, and permission registry |
| `models/`, `managers/`, `querysets/` | Sales records and their tenant-aware query interfaces |
| `selectors/` | Scoped read paths, including reporting |
| `services/order/` | Order creation, line changes, approval, confirmation, cancellation, and transitions |
| `services/availability/`, `services/reservation/` | Stock checks, availability policy, reservation lifecycle, and expiry |
| `services/fulfilment/` | Fulfillment state, picking, packing, dispatch, and reversal |
| `services/sales_returns/` | Return request, approval, receipt, disposition, and stock reversal |
| `services/customer/` | Customer/contact operations and validation |
| `services/integration/` | Catalog, warehouse, inventory availability, and inventory posting adapters |
| `services/sales_audit/` | Sales audit-event creation |
| `tasks/` | Celery notifications, expirations, reconciliation, and cleanup |
| `management/commands/` | Operator-invoked expiration, reconciliation, and audit-retention commands |

## API

The sales API is mounted at:

```text
/api/t/<tenant_slug>/sales/
```

The DRF router exposes resource groups for:

```text
orders, order-lines, order-confirmation, order-approval,
order-cancellation, availability, reservations, fulfilments, dispatches,
returns, return-reasons, customers, customer-contacts, policies, notes
```

Viewsets use the resolved sales actor and tenant-scoped querysets; permissions
and service assertions enforce access at both the API and domain-service
boundaries.

## Business rules and lifecycle

### Order creation and confirmation

Orders are created as drafts. Creation validates the customer and warehouse
within the actor's tenant, resolves catalog records, validates quantities and
prices, applies discounts and tax, and computes order totals. An idempotency
key can return an existing order rather than create a duplicate.

Confirmation checks customer status and credit limits, evaluates configured
approval requirements, and normally verifies stock availability. The default
order reservation policy is `on_confirm`; confirmation reserves eligible
lines and updates both sales and inventory reservation records. The explicit
`skip_availability` option bypasses both availability validation and
automatic reservation for callers that need that behavior. Manual and
disabled reservation policies do not automatically reserve stock.

### Availability and inventory

Stock availability is based on on-hand inventory less inventory reservations
and any sales-only reservations that are not mirrored by an inventory
reservation. This avoids counting a linked reservation twice. Sales
reservations carry the order/line relationship while the linked inventory
reservation protects the warehouse balance.

### Fulfillment and dispatch

Fulfillment requires reservable order lines. Picking and packing progress the
fulfillment state, and the fulfillment must reach its required quantity before
it is ready for dispatch. Dispatch posts inventory issues, commits linked
reservations, and stores the resulting movement for possible reversal.
Cancellation or failure after issue posts a compensating inventory movement.

### Returns

Return requests are limited to eligible order states and dispatched
quantities. The service validates reason, requested quantities, associated
dispatch, and the return window. After approval and receipt, each line can be
marked for restock or write-off. Restock increases inventory; write-off does
not.

### Tenant safety and audit

Sales operations resolve an actor for a tenant and scope reads and writes to
that tenant. Cross-tenant records are rejected by sales assertions rather
than accepted based on caller-supplied IDs alone. Order, reservation,
fulfillment, dispatch, and return operations record audit events.

## Tests

The sales test suite contains **432 tests** across:

- `tests/api/` — endpoint behavior, permissions, serializers, throttles, and
  resource actions.
- `tests/services/` — order, customer, reservation, availability,
  fulfillment, dispatch, inventory integration, and return business rules.
- `tests/unit/` — model/queryset behavior and focused domain logic.
- `tests/integration/` — purchase-to-sale reservation, availability-to-issue,
  dispatch, and return-to-stock workflows.
- `tests/concurrency/` — concurrent availability reads, reservations,
  dispatch transitions, and return approvals.
- `tests/isolation/` — cross-tenant read/write boundaries, background-task
  scoping, ignored tenant headers, and URL manipulation.
- `tests/tasks/` — cleanup, order lifecycle, reservation expiry, and task
  behavior.
- `tests/test_smoke.py` — broad application smoke checks.

Run all sales tests from the repository root:

```powershell
.\flow\Scripts\python.exe -m pytest apps\sales\tests\ -v
```

Run a focused suite:

```powershell
.\flow\Scripts\python.exe -m pytest apps\sales\tests\integration\ -v
.\flow\Scripts\python.exe -m pytest apps\sales\tests\concurrency\ -v
```

The final combined verification run collected 438 tests and passed: all 432
sales tests plus the six inventory ledger tests used to verify stock reversal.
The inventory ledger regression can be run separately:

```powershell
.\flow\Scripts\python.exe -m pytest apps\inventory\tests\test_services\test_ledger.py -v
```

## Troubleshooting notes

- [API test troubleshooting](./api_troubleshoot.md)
- [Service test troubleshooting](./services_troubleshoot.md)
- [Isolation test troubleshooting](./isolation_troubleshoot.md)
- [Task test troubleshooting](./tasks_troubleshoot.md)
- [Integration and concurrency troubleshooting](./integration_concurrency_troubleshoot.md)

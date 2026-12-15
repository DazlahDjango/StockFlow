# Reporting data-provider tests

The Reporting data tests exercise the database-backed providers in
`apps/reporting/services/data/`. They check that each public getter executes
against a tenant scope and that representative data from the connected apps
appears in provider results.

## At a glance

| What is checked | How |
| --- | --- |
| Public API breadth | Enumerate each provider module's `__all__` and call every exported getter |
| Lazy database work | Materialize QuerySets and nested collection results so query errors surface in the test |
| Required arguments | Supply representative IDs and values for getters with required keyword arguments |
| Returned records | Seed one tenant-owned record for each provider model family and assert it is returned |
| Scoping and calculations | Assert login-attempt tenant isolation, procurement Decimal totals, and warehouse capacity levels |
| Shared helpers | Test date windows, time zones, missing tenants, Decimal formatting, and warehouse filtering |

```mermaid
flowchart LR
    A["Nine provider modules"] --> B["Public names in __all__"]
    B --> C["Invoke each getter with tenant scope"]
    C --> D["Materialize lazy results"]
    D --> E["Report all getter failures"]
    C --> F["Check representative records and contracts"]
    F --> G["Validate tenant scope and calculated values"]
```

## Full public-getter smoke test

`test_every_public_getter_evaluates_and_reads_representative_records` in
[test_all_public_provider_getters.py](../../../apps/reporting/tests/data/test_all_public_provider_getters.py)
maintains the module list for:

- Accounts
- Catalog
- Inventory
- Procurement
- Reporting aggregates and activity
- Sales
- Suppliers
- Tenants
- Warehouse

For each module, the test walks `__all__`, verifies each name is callable, and
inspects its signature. Getters that require extra keyword arguments receive
valid test values from the `required_arguments` mapping. If a new getter adds a
required argument without a corresponding test value, the test reports it.

The test invokes each getter with the tenant's `data_scope`. It recursively
materializes QuerySets, dictionaries, and collection results; this is important
because a getter returning a lazy QuerySet can appear to succeed until a caller
actually evaluates it. Exceptions are collected with their fully qualified
getter name and reported together. A lower-bound guard also helps catch an
accidentally truncated provider export list.

This is a smoke-and-contract strategy, not an assertion that every getter has
an individually authored expected-value test. Selected getters are additionally
checked for representative returned records and calculation/scoping behavior.

## Tenant-backed sample data

The `provider_records` fixture in
[conftest.py](../../../apps/reporting/tests/data/conftest.py) builds on the
shared tenant, user, warehouse, product, supplier, customer, and stock fixtures.
It reuses the apps' test factories where available and creates related records
with matching tenant and foreign-key data.

| Provider area | Representative records |
| --- | --- |
| Accounts | Session, MFA device, login attempt, API key, role, permission, password reset, email verification |
| Catalog | Category and product, unit of measure, attribute/value, variant, image |
| Inventory | Balance, movement, reservation, transfer/line, adjustment/line, count/line, reason, movement reference |
| Procurement | Request/line, order/line, posted receipt/line, approval, sequence, supplier reference |
| Sales | Customer, order/line, reservation, fulfilment, dispatch, return, policy |
| Suppliers | Supplier, contact, address, document, category, bank account, note, setting, quota |
| Tenants | Tenant membership/settings plus invitation, domain, and quota |
| Warehouse | Warehouse/settings, location, user assignment, warehouse-level and location-level capacity |
| Reporting | Daily and period aggregates, activity/audit entries, export job, saved report, report run |

The test then checks that representative records from each family are present
in the corresponding getter results. Filtered getters are also invoked by the
smoke pass, including cases with required IDs.

## Focused contract checks

The broad getter pass is complemented by assertions for behaviors most likely
to regress:

- **Login attempts:** a tenant's attempt is returned, while an attempt for a
  user in another tenant is excluded. `LoginAttempt` has no tenant field, so the
  provider scopes it through the tenant's users.
- **Procurement totals:** typed Decimal aggregations are checked for order-line
  values, outstanding quantities, receipt totals, order-value trends, product
  frequency, and warehouse throughput.
- **Warehouse capacities:** a capacity without a location is classified as
  warehouse-level; one with a location is classified as location-level. The
  tests also cover the settings breakdown's `location_code_strategy` field and
  fail-closed behavior without a tenant.
- **Shared data helpers:** `date_bounds` covers explicit date ranges and rolling
  windows, including a non-UTC timezone. `tenant_or_none`, `decimal_str`, and
  `apply_warehouse_ids` cover missing values, numeric conversion, selected
  warehouse IDs, and an empty warehouse scope.

These assertions caught provider defects that a simple import or return-type
check would miss: filtering login attempts on a nonexistent tenant field,
mixing integer and Decimal aggregation fallbacks, referencing a nonexistent
`LocationCapacity` model, and querying a nonexistent warehouse-settings field.

## Running the tests

Run only the all-getter coverage while editing the harness:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\data\test_all_public_provider_getters.py -v --reuse-db --tb=short
```

Run the complete Reporting data-provider test directory:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\data\ -v --reuse-db --tb=short
```

The most recent focused directory run completed with **62 passed**. It did not
run the full application test suite.

## Extending the coverage

When adding a public getter:

1. Export it in the provider module's `__all__`; the smoke test will discover
   and invoke it automatically.
2. If the signature adds a required argument, add a representative value to
   `required_arguments`. Prefer an ID from `provider_records` when the argument
   identifies a seeded model.
3. If the getter reads a model family not represented in the fixture, seed a
   tenant-consistent record using the app factory or a focused model setup.
4. Add an explicit result assertion when the getter introduces important
   filtering, aggregation, or output-shape behavior. The smoke pass alone only
   proves invocation and successful evaluation.
5. Run the focused file, then the full `apps/reporting/tests/data/` directory.

## Coverage limits

The dynamic pass ensures every currently exported getter is invoked and its
lazy results are evaluated. It does not prove every optional filter
combination, status value, or aggregate's business meaning. Those behaviors
should receive focused assertions when changed. The seeded dataset is intended
to exercise representative provider families without replacing app-specific
domain tests.

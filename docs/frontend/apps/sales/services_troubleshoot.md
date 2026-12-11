# Sales Services TypeScript Troubleshooting & Refactoring Log

**Scope:** `frontend/src/services/sales/*.ts`  
**Compiler Config:** `frontend/tsconfig.app.json` (`strict: true`, `noPropertyAccessFromIndexSignature: true`, `noUncheckedIndexedAccess: true`)

---

## 1. Summary of Issues Resolved

1. **`TS4111` (`noPropertyAccessFromIndexSignature`) across 9 sales service files** — caused by dot-notation property writes (`params.status = ...`) on objects typed as `Record<string, string>`.
2. **`TS2416`, `TS2558`, and `TS2740` in `order_cancellation.service.ts`** — caused by `OrderCancellationService.request(...)` shadowing the generic `protected request<T>(...)` method inherited from `SalesBaseService`.

---

## 2. Issue 1: `TS4111` in `build*Query` Helpers

### Root Cause

In `frontend/tsconfig.app.json`, `"noPropertyAccessFromIndexSignature": true` is enabled. When a variable is typed as `Record<string, string>` (or `{ [key: string]: string }`), TypeScript treats every key as coming from an index signature. Accessing or assigning properties with dot notation (for example, `params.status = ...`) triggers:

> `error TS4111: Property 'status' comes from an index signature, so it must be accessed with ['status'].`

Note on `{ [key: string]: string }`: replacing `Record<string, string>` with `{ [key: string]: string }` does **not** bypass `noPropertyAccessFromIndexSignature`—`Record<string, string>` is itself an alias for `{ [key: string]: string }`, so both are index-signature types and both enforce bracket notation (`params["status"]`).

### What Was Changed

In `frontend/src/services/sales/base.service.ts`:

- Added the `SalesQueryParams` type alias (`Record<string, string>`).
- Added a shared generic helper `buildSalesQuery<T extends object>(filters: T): SalesQueryParams`:

```ts
export type SalesQueryParams = Record<string, string>;

export const buildSalesQuery = <T extends object>(filters: T): SalesQueryParams => {
    const params: SalesQueryParams = {};
    for (const [key, value] of Object.entries(filters)) {
        if (Array.isArray(value)) {
            if (value.length > 0) {
                params[key] = value.join(",");
            }
        } else if (typeof value === "boolean" || typeof value === "number") {
            params[key] = String(value);
        } else if (typeof value === "string" && value.length > 0) {
            params[key] = value;
        }
    }
    return params;
};
```

**Why this approach was chosen:**
- **Eliminates `TS4111`:** Dynamic key assignment uses bracket notation (`params[key] = ...`), which satisfies `noPropertyAccessFromIndexSignature`.
- **Eliminates duplication:** All 10 per-resource query builders previously implemented the exact same serialization rules (join non-empty arrays with `","`, stringify booleans, include non-empty strings, omit `undefined`/empty values).
- **Type-safe and extensible:** Accepts any filter interface via `<T extends object>` and returns `SalesQueryParams` (`Record<string, string>`), matching Axios `params`.

### What Was Removed (and Why)

Removed the 10 duplicated local `build*Query` functions from 9 service files and replaced their call sites with `buildSalesQuery(filters)` imported from `./base.service`:

| File | Removed Function(s) | Replaced Call Site(s) |
| --- | --- | --- |
| `customer.service.ts` | `buildCustomerQuery`, `buildContactQuery` | `list`, `export`, `listContacts` |
| `dispatch.service.ts` | `buildDispatchQuery` | `list` |
| `fulfilment.service.ts` | `buildFulfilmentQuery` | `list` |
| `order_cancellation.service.ts` | `buildCancellationQuery` | `list` |
| `order.service.ts` | `buildOrderQuery` | `list`, `export` |
| `reservation.service.ts` | `buildReservationQuery` | `list` |
| `return_order.service.ts` | `buildReturnQuery` | `list` |
| `sales_note.service.ts` | `buildNoteQuery` | `list` |
| `sales_policy.service.ts` | `buildPolicyQuery` | `list` |

**Why they were removed:**
- Keeping 10 separate `build*Query` functions meant maintaining ~200 lines of repetitive field-by-field `if (filters.x) params['x'] = ...` boilerplate.
- Any new filter field added to `@/types/sales` would otherwise have to be manually wired in both the type definition and the service's `build*Query` function; `buildSalesQuery` handles new string, array, boolean, and number filter fields automatically.

---

## 3. Issue 2: Method Shadowing in `OrderCancellationService`

### Root Cause

`SalesBaseService` defines a generic protected HTTP helper:

```ts
protected async request<T>(config: AxiosRequestConfig, options: SalesRequestOptions = {}): Promise<T>
```

`OrderCancellationService` (which extends `SalesBaseService`) defined a public method with the **same name** `request`:

```ts
async request(tenantSlug: string, payload: CancellationRequestPayload, options: SalesRequestOptions = {}): Promise<Cancellation>
```

Because `OrderCancellationService.request` shadowed `SalesBaseService.request<T>`:
1. **TS2416:** Its signature `(tenantSlug: string, payload: CancellationRequestPayload, ...)` was incompatible with `SalesBaseService.request<T>(config: AxiosRequestConfig, ...)`.
2. **TS2558:** Every `this.request<Cancellation>(...)` and `this.request<SalesOrder>(...)` call inside `get`, `request`, `approve`, `reject`, and `order` resolved to `OrderCancellationService.request` (which takes 0 type arguments) instead of `SalesBaseService.request<T>`.
3. **TS2740:** In `order()`, `this.request<SalesOrder>(...)` was inferred as returning `Promise<Cancellation>`, which is missing `SalesOrder` properties.
4. **Runtime bug:** Calling `orderCancellationService.request(...)` would have called `this.request(...)` recursively with an `AxiosRequestConfig` object instead of `tenantSlug`, failing at runtime.

### What Was Changed

In `frontend/src/services/sales/order_cancellation.service.ts`:

- Renamed `OrderCancellationService.request` to `OrderCancellationService.requestCancellation`:

```ts
async requestCancellation(tenantSlug: string, payload: CancellationRequestPayload, options: SalesRequestOptions = {}): Promise<Cancellation> {
    return this.request<Cancellation>({ url: SALES_API.orderCancellation(tenantSlug), method: "POST", data: payload }, options);
}
```

**Why:**
- Removes the name collision with `SalesBaseService.request<T>` while keeping the domain intent clear (`orderCancellationService.requestCancellation(...)`).
- Restores proper inheritance so all `this.request<...>(...)` calls in `OrderCancellationService` resolve to `SalesBaseService.request<T>`.
- Checked the rest of `frontend/src/` prior to renaming: no external callers of `orderCancellationService.request` existed.

---

## 4. Verification

Ran TypeScript typechecking for the frontend app:

```powershell
cd frontend
npx tsc -p tsconfig.app.json --noEmit
```

- **Result:** `0` errors in `frontend/src/services/sales/**`.

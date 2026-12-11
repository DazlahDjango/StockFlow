# Sales Store Slices TypeScript Troubleshooting & Fix Log

**Scope:** `frontend/src/store/sales/slices/*.ts`  
**Compiler Config:** `frontend/tsconfig.app.json` (`strict: true`)

---

## 1. Summary of Issue Resolved

- **`TS2345` across 11 sales slice files (35 errors total):**  
  `Argument of type 'string' is not assignable to parameter of type '{ payload: string; type: string; }'.`

---

## 2. Root Cause

In `frontend/src/store/sales/slices/shared.ts`, the `applyError` helper was typed as:

```ts
export const applyError = (state: SalesAsyncState, action: PayloadAction<string>): void => {
    state.loading = false;
    state.error = action.payload;
};
```

However, every `.rejected` case in the sales slices calls `applyError` with a fallback error **string** extracted from `action.error.message` (because `createAsyncThunk` rejected actions carry `action.error.message`, not a `PayloadAction<string>`):

```ts
.addCase(fetchCustomers.rejected, (state, action) => applyError(state.customers, action.error.message ?? "Failed to fetch customers"))
```

Because `applyError` expected `{ payload: string; type: string }` (`PayloadAction<string>`) instead of `string`:
1. TypeScript flagged all 35 call sites across `actor.slice.ts`, `availability.slice.ts`, `customer.slice.ts`, `dispatch.slice.ts`, `fulfilment.slice.ts`, `note.slice.ts`, `order_approval.slice.ts`, `order_cancellation.slice.ts`, `order.slice.ts`, `reservation.slice.ts`, `return.slice.ts`, and `sales_policy.slice.ts` with `TS2345`.
2. At runtime, `action.payload` on a `string` evaluates to `undefined`, meaning `state.error` would have been set to `undefined` instead of the error message string.

---

## 3. What Was Changed (and Why)

In `frontend/src/store/sales/slices/shared.ts` (lines 48–51):

```ts
export const applyError = (state: SalesAsyncState, message: string): void => {
    state.loading = false;
    state.error = message;
};
```

### What Was Removed
- Removed the `action: PayloadAction<string>` parameter type and `action.payload` property access from `applyError`.

### Why This Approach Was Chosen
- **Matches all 35 callers:** Every `.rejected` handler in `src/store/sales/slices/` already passes a `string` (`action.error.message ?? "..."`); none pass a `PayloadAction<string>`.
- **Fixes both compile-time and runtime behavior:** `state.error` now receives the actual error message string instead of `undefined`.
- **Single-point fix:** Updating `applyError` in `shared.ts` resolves all 35 `TS2345` errors without duplicating changes across 12 slice files.
- Note: `applyPaginated` and `applyDetail` in `shared.ts` still take `PayloadAction<...>` because `.fulfilled` handlers pass the full `action` object (`applyPaginated(state.customers, action)`, `applyDetail(state.customerDetail, action)`), so those were left unchanged.

---

## 4. Verification

Ran TypeScript typechecking for the frontend app:

```powershell
cd frontend
npx tsc -p tsconfig.app.json --noEmit
```

- **Result:** `0` errors in `frontend/src/store/sales/**`.

# Sales Hooks & Providers TypeScript Troubleshooting & Fix Log

**Scope:**  
- `frontend/src/store/sales/selectors/base.selectors.ts`  
- `frontend/src/hooks/sales/useOrders.ts`  
- `frontend/src/hooks/sales/useOrderLines.ts`  
- `frontend/src/hooks/sales/useOrderConfirmation.ts`  
- `frontend/src/hooks/sales/useSalesActor.ts`  
- `frontend/src/providers/sales/SalesProvider.tsx`

**Compiler Config:** `frontend/tsconfig.app.json` (`strict: true`, `noUnusedLocals: true`)

---

## 1. Summary of Issues Resolved

1. **`TS2322` in `useCustomers.ts`, `useOrderApproval.ts`, and `useOrders.ts`:**  
   `Type 'string | SalesApiError | null' is not assignable to type 'string | null'.`
2. **`TS2322` in `useOrders.ts` and `useOrderLines.ts`:**  
   `getById` return type mismatch (`SalesOrderListItem | null` vs `SalesOrder | null`; `SalesOrderLineListItem | null` vs `SalesOrderLine | null`).
3. **`TS6133` in `useOrderConfirmation.ts`:**  
   `'dispatch' is declared but its value is never read.`
4. **`TS2322` in `SalesProvider.tsx`:**  
   `Type 'Record<string, unknown> | null' is not assignable to type 'SalesPolicySnapshot | null'.`

---

## 2. Hooks Fixes

### 2.1 `selectError` Return Type (`base.selectors.ts` → `useCustomers.ts`, `useOrderApproval.ts`, `useOrders.ts`)

- **Root Cause:**  
  `SalesAsyncState.error` in `src/store/sales/types.ts` is typed as `string | null`, and `applyError` in `src/store/sales/slices/shared.ts` stores only `string`. However, `selectError` in `src/store/sales/selectors/base.selectors.ts` declared an explicit return type of `SalesApiError | string | null`. Any hook forwarding `selectOrdersError`, `selectCustomersError`, or `selectOrderApprovalError` into a `Result` interface with `error: string | null` failed with `TS2322`.
- **What Was Changed:**  
  Updated `selectError` in `frontend/src/store/sales/selectors/base.selectors.ts` to return `string | null`.
- **What Was Removed:**  
  Removed `SalesApiError |` from `selectError`'s return type and removed the unused `import type { SalesApiError } from "@/services/sales"` in `base.selectors.ts`.

### 2.2 `getById` Return Types (`useOrders.ts` & `useOrderLines.ts`)

- **Root Cause:**  
  `selectOrderById` and `selectOrderLineById` call `base.selectById`, which returns the detail entity type `T | null` (`SalesOrder | null` and `SalesOrderLine | null`) from `byId: Record<string, T>`. However, `UseOrdersResult.getById` and `UseOrderLinesResult.getById` were typed to return the list-item type (`SalesOrderListItem | null` and `SalesOrderLineListItem | null`).
- **What Was Changed:**  
  - In `frontend/src/hooks/sales/useOrders.ts`: updated `UseOrdersResult.getById` to `(orderId: string) => SalesOrder | null`.
  - In `frontend/src/hooks/sales/useOrderLines.ts`: updated `UseOrderLinesResult.getById` to `(lineId: string) => SalesOrderLine | null`.

### 2.3 Unused `dispatch` (`useOrderConfirmation.ts`)

- **Root Cause:**  
  `useOrderConfirmation` calls `orderConfirmationService` directly rather than dispatching Redux thunks, leaving `const dispatch = useAppDispatch()` unused under `noUnusedLocals: true` (`TS6133`).
- **What Was Removed:**  
  Removed `import { useAppDispatch } from "@/store/hooks"` and `const dispatch = useAppDispatch();` from `frontend/src/hooks/sales/useOrderConfirmation.ts`.

---

## 3. Providers Fix

### 3.1 `policies` Type Widening (`useSalesActor.ts` → `SalesProvider.tsx`)

- **Root Cause:**  
  Both `SalesActorState.policies` (in `src/store/sales/types.ts`) and `SalesContextValue.policies` (in `src/contexts/sales/types.ts`) are typed as `SalesPolicySnapshot | null`. However, `UseSalesActorResult.policies` in `frontend/src/hooks/sales/useSalesActor.ts` was typed as `Record<string, unknown> | null`, widening the selector's `SalesPolicySnapshot | null` type. When `SalesProvider.tsx` passed `policies` from `useSalesActor()` into `<SalesContext.Provider value={value}>`, TypeScript rejected `Record<string, unknown> | null` as incompatible with `SalesPolicySnapshot | null` (`TS2322`).
- **What Was Changed:**  
  In `frontend/src/hooks/sales/useSalesActor.ts`, imported `SalesPolicySnapshot` from `@/types/sales` and updated `UseSalesActorResult.policies` from `Record<string, unknown> | null` to `SalesPolicySnapshot | null`.
- **Why:**  
  Preserves the exact `SalesPolicySnapshot | null` type from the Redux selector through `useSalesActor` into `SalesProvider` and `SalesContext`.

---

## 4. Verification

Ran TypeScript typechecking for the frontend app:

```powershell
cd frontend
npx tsc -p tsconfig.app.json --noEmit
```

- **Result:** `0` errors in `frontend/src/hooks/sales/**`, `frontend/src/providers/sales/**`, `frontend/src/contexts/sales/**`, and `frontend/src/store/sales/**`.

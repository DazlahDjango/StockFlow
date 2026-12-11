# Sales Store Middleware TypeScript Troubleshooting & Fix Log

**Scope:**  
- `frontend/src/store/sales/middleware/sales.middleware.ts`  
- `frontend/src/store/sales/middleware/index.ts`  
- `frontend/src/store/sales/slices/actor.slice.ts`  
- `frontend/src/store/store.ts`

**Compiler Config:** `frontend/tsconfig.app.json` (`strict: true`)

---

## 1. Summary of Issues Resolved

1. **`sales.middleware.ts` (`TS2339`, `TS2345`, `TS18046`):**
   - `Property 'current' does not exist on type '{ tenant: TenantState; ... }'` (`state.tenants.current` instead of `state.tenants.tenant.current`).
   - `Argument of type 'unknown' is not assignable to parameter of type 'RootState'` (`listenerApi.getState()` typed as `unknown`).
   - `'currentState'` and `'previousState'` typed as `unknown` in `predicate`.
   - `Property 'payload' does not exist on type 'Action'` inside the `setActor` listener effect.
2. **`store.ts` (`TS2305`, `TS2724`):**
   - `Module '"./sales"' has no exported member 'salesListenerMiddleware'.`
   - `Module '"./sales"' has no exported member named 'salesErrorMiddleware'.`

---

## 2. Issue 1: Untyped Listener Middleware & Wrong Tenant State Path (`sales.middleware.ts` & `actor.slice.ts`)

### Root Causes

1. **Wrong `RootState` path for current tenant:**  
   `RootState.tenants` is a combined reducer containing `{ tenant, membership, invitation, domain, settings, context }`. The active tenant lives at `state.tenants.tenant.current`, not `state.tenants.current`.
2. **Untyped `createListenerMiddleware()`:**  
   Calling `createListenerMiddleware()` without `<RootState, AppDispatch>` defaults `getState()`, `currentState`, and `previousState` to `unknown`, causing `TS2345` on `selectTenantSlug(listenerApi.getState())` and `TS18046` in the tenant-change `predicate`.
3. **Untyped `setActor` reducer & `isAnyOf(setActor)`:**  
   In `actor.slice.ts`, `setActor: (state, action) => { ... }` had an untyped `action` parameter, and `sales.middleware.ts` used `matcher: isAnyOf(setActor)` on an untyped listener, so `action` in `effect` was narrowed only to `Action` (no `payload` property).

### What Was Changed (and Why)

1. **`frontend/src/store/sales/slices/actor.slice.ts`:**
   - Typed `setActor` as `(state, action: PayloadAction<SalesActor | null>) => { ... }`.
   - **Why:** Gives `setActor` an explicit payload type (`SalesActor | null`), which RTK's `actionCreator` listener uses to infer `action.payload`.

2. **`frontend/src/store/sales/middleware/sales.middleware.ts`:**
   - Typed the middleware and `startListening` helper using `RootState` and `AppDispatch`:
     ```ts
     export const salesListenerMiddleware = createListenerMiddleware<RootState, AppDispatch>();
     const startSalesListening = salesListenerMiddleware.startListening as TypedStartListening<RootState, AppDispatch>;
     ```
   - Fixed `selectTenantSlug` to read `state.tenants.tenant.current?.slug ?? null` and reused it in both the `setActor` effect and the tenant-change `predicate` (removing duplicated `.current?.slug` lookups).
   - Switched `matcher: isAnyOf(setActor)` to `actionCreator: setActor`.
   - **Why:** `TypedStartListening<RootState, AppDispatch>` types `listenerApi.getState()`, `currentState`, and `previousState` as `RootState`, and `actionCreator: setActor` narrows `action` to `PayloadAction<SalesActor | null>`.

### What Was Removed
- Removed the untyped `createListenerMiddleware()` call, the `isAnyOf` import/matcher (only one action creator was being listened to), the duplicate `fetchSalesActor` import line, and the incorrect `state.tenants.current?.slug` / `currentState.tenants.current?.slug` / `previousState.tenants.current?.slug` accesses.

---

## 3. Issue 2: Missing Middleware Re-Exports (`sales/middleware/index.ts` & `store.ts`)

### Root Cause

`frontend/src/store/store.ts` imports `{ salesListenerMiddleware, salesErrorMiddleware } from "./sales"` (which re-exports `./middleware`), and registers `.prepend(salesListenerMiddleware.middleware)` and `.concat(salesErrorMiddleware)`. However, `frontend/src/store/sales/middleware/index.ts` only exported `salesMiddleware` (the combined array) and did not export `salesListenerMiddleware` or `salesErrorMiddleware`.

### What Was Changed (and Why)

In `frontend/src/store/sales/middleware/index.ts`:

```ts
export { salesListenerMiddleware } from "./sales.middleware";
export { salesErrorMiddleware, classifySalesError } from "./error.middleware";
```

- **Why:** Exposes the individual middleware instances expected by `store.ts` while preserving the existing `salesMiddleware` array export for any consumers that prefer the bundled export.

---

## 4. Verification

Ran TypeScript typechecking for the frontend app:

```powershell
cd frontend
npx tsc -p tsconfig.app.json --noEmit
```

- **Result:** `0` errors in `frontend/src/store/sales/**` and `frontend/src/store/store.ts`.

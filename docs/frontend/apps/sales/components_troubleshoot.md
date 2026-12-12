# Sales Components TypeScript Troubleshooting & Fix Log

**Scope:** `frontend/src/components/sales/**/*.tsx` (24 files, 46 errors resolved)  
**Compiler Config:** `frontend/tsconfig.app.json` (`strict: true`, `noUnusedLocals: true`, `noUnusedParameters: true`, `noUncheckedIndexedAccess: true`)

---

## 1. Summary of Issues Resolved

1. **Missing `ReactNode` type imports (`TS2304`)** — 2 files
2. **Unused imports, hooks, and props (`TS6133`, `TS6192`, `TS2724`)** — 15 files
3. **`noUncheckedIndexedAccess` array indexing in line editors & reorder dialog (`TS2322`)** — 5 files
4. **Non-existent DTO properties on list items (`TS2339`)** — 3 files
5. **Nullable form input values (`TS2322`)** — 3 files
6. **Invalid `MoneyText` variant prop (`TS2322`)** — 1 file

---

## 2. Detailed Changes by Category

### 2.1 Missing `ReactNode` Type Imports (`TS2304`)
- **`common/CustomerBadge.tsx` & `common/OrderPriorityBadge.tsx`:**
  - **Cause:** `typeIcons` and `priorityIcons` used `ReactNode` without importing it.
  - **Changed:** Added `import type { ReactNode } from "react";` (type-only import for `verbatimModuleSyntax: true`).

### 2.2 Unused Imports, Variables, and Props (`TS6133`, `TS6192`, `TS2724`)
- **Removed unused imports** flagged under `noUnusedLocals`:
  - `availability/AvailabilityCheckForm.tsx`: removed `SalesFormActions`
  - `customers/CustomerCard.tsx`: removed `User`
  - `customers/CustomerCreateForm.tsx`: removed `CustomerBadge`
  - `customers/CustomerDetail.tsx`: removed `SalesToolbar`
  - `customers/CustomerEditForm.tsx`: removed `useEffect`
  - `dispatches/DispatchTable.tsx`: removed `CheckCircle`, `XCircle`, `AlertTriangle`
  - `fulfilments/FulfilmentCard.tsx`: removed `CheckCircle`, `User`
  - `fulfilments/FulfilmentPickPanel.tsx`: removed `useSalesActor` import and unused `const { can } = useSalesActor()` (component uses `<SalesScopeGuard>` instead)
  - `notes/NoteCard.tsx`: removed `Eye`
  - `orders/OrderExportDialog.tsx`: removed `Download`, `SalesFormField`
  - `orders/OrderFilters.tsx`: removed `Calendar`
  - `orders/OrderLineEditor.tsx`: removed `useState`
  - `orders/OrderTable.tsx`: removed `ShieldAlert`, `Package`
  - `returns/ReturnTable.tsx`: removed `XCircle`, `PackageCheck`, `RotateCcw`
  - `orders/OrderDetail.tsx`: removed unused `useState`, `MoneyText`, `SalesTableShell`, `SalesDrawer`, and the unused placeholder import `{ useOrderLines, useOrderApprovals } from "@/hooks/sales"` (which also triggered `TS2724` because the hook is `useOrderApproval`).
- **Unused props in `orders/OrderDetail.tsx`:**
  - **Changed:** Renamed destructured `tenantSlug`, `onEdit`, and `onHold` to `tenantSlug: _tenantSlug`, `onEdit: _onEdit`, and `onHold: _onHold` rather than deleting them from `OrderDetailProps`, preserving the component's public prop contract for callers.

### 2.3 `noUncheckedIndexedAccess` Array Indexing (`TS2322`)
- **`orders/OrderCreateForm.tsx`, `orders/OrderLineEditor.tsx`, `returns/ReturnCreateForm.tsx`, `returns/ReturnEditLinesForm.tsx`:**
  - **Cause:** With `noUncheckedIndexedAccess: true`, `newLines[index]` has type `T | undefined`, so `{ ...newLines[index], [field]: value }` made required fields (like `quantity`) optional (`string | undefined`), failing assignment to `SalesOrderLineCreatePayload` / `ReturnOrderLineCreatePayload`.
  - **Changed:** Replaced index mutation with `.map((line, i) => (i === index ? { ...line, [field]: value } : line))`.
- **`orders/OrderLineReorderDialog.tsx`:**
  - **Cause:** Tuple destructuring swap `[newItems[index - 1], newItems[index]] = [newItems[index], newItems[index - 1]]` failed because indexed elements are `SalesOrderLineListItem | undefined`.
  - **Changed:** Extracted a shared `moveItem(index, target)` helper that guards `if (!current || !swap) return;` before swapping, and delegated `moveUp` / `moveDown` to it.

### 2.4 Non-Existent Properties on List Item DTOs (`TS2339`)
- **`fulfilments/FulfilmentCard.tsx`:**
  - **Cause:** `FulfilmentListItem` does not define `assigned_to_id`.
  - **Removed:** Removed the `Assigned: {fulfilment.assigned_to_id || "Unassigned"}` row and its unused `User` icon import.
- **`returns/ReturnCard.tsx` & `returns/ReturnTable.tsx`:**
  - **Cause:** `ReturnOrderListItem` does not define `currency`.
  - **Changed:** Removed `currency={returnOrder.currency}` / `currency={r.currency}` from `<MoneyText>` so it falls back to `MoneyText`'s default currency (`"KES"`).

### 2.5 Nullable Input `value` Props (`TS2322`)
- **`reservations/ReservationCreateForm.tsx` (`formData.line_id`), `returns/ReturnCreateForm.tsx` (`line.order_line_id`), `returns/ReturnEditLinesForm.tsx` (`line.order_line_id`):**
  - **Cause:** Payload fields typed as `string | null | undefined` cannot be passed directly to `<input value={...} />`.
  - **Changed:** Coalesced with `?? ""` (`value={formData.line_id ?? ""}` and `value={line.order_line_id ?? ""}`).

### 2.6 Invalid `MoneyText` Variant (`TS2322`)
- **`reports/AgingReportTable.tsx`:**
  - **Cause:** `MoneyText` supports `"default" | "positive" | "negative" | "muted"` (and `sales.css` has no `.sls-money-warning` class), so `variant="warning"` on the 60-day bucket failed typechecking.
  - **Changed:** Updated `variant="warning"` to `variant="default"`.

---

## 3. Verification

Ran TypeScript typechecking for the frontend app:

```powershell
cd frontend
npx tsc -p tsconfig.app.json --noEmit
```

- **Result:** `0` errors in `frontend/src/components/sales/**`.

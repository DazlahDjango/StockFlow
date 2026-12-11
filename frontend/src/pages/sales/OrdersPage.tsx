// frontend/src/pages/sales/OrdersPage.tsx

import { useCallback, useEffect, useMemo, useState } from "react";
import { Plus } from "lucide-react";
import { useSalesContext } from "@/contexts/sales";
import { useOrders } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer, SalesFilterBar } from "@/components/sales/common";
import { OrderList, OrderFilters, OrderCreateForm, OrderConfirmDialog, OrderCancelDialog } from "@/components/sales/orders";

export const OrdersPage = () => {
    const { tenantSlug, activeOrderTab, orderViewMode, setOrderViewMode } = useSalesContext();
    const { items, loading, fetchAll, clear, detail, detailLoading } = useOrders(tenantSlug);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [drawer, setDrawer] = useState<{ mode: "create" | "view" | "edit" | null; id: string | null }>({ mode: null, id: null });
    const [confirmId, setConfirmId] = useState<string | null>(null);
    const [cancelId, setCancelId] = useState<string | null>(null);

    const filters = useMemo(() => {
        const f: Record<string, string> = {};
        if (search) f["search"] = search;
        if (status) f["status"] = status;
        if (activeOrderTab === "open") f["open"] = "true";
        if (activeOrderTab === "pending_approval") f["pending_approval"] = "true";
        if (activeOrderTab === "on_hold") f["on_hold"] = "true";
        return f;
    }, [search, status, activeOrderTab]);

    useEffect(() => { fetchAll(filters as never).catch(() => undefined); }, [fetchAll, filters]);

    const closeDrawer = useCallback(() => { setDrawer({ mode: null, id: null }); clear(); }, [clear]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader
                title="Sales Orders"
                description="Manage order lifecycle from draft through dispatch and returns"
                actions={<button className="sls-btn sls-btn-primary" onClick={() => setDrawer({ mode: "create", id: null })}><Plus size={16} /> New Order</button>}
            />

            <OrderFilters
                searchTerm={search}
                onSearchChange={setSearch}
                statusFilter={status}
                onStatusChange={setStatus}
                viewMode={orderViewMode}
                onViewModeChange={setOrderViewMode}
            />

            {(search || status) && (
                <SalesFilterBar
                    chips={[
                        ...(search ? [{ key: "search", label: `Search: ${search}`, onRemove: () => setSearch("") }] : []),
                        ...(status ? [{ key: "status", label: `Status: ${status}`, onRemove: () => setStatus("") }] : []),
                    ]}
                    onClearAll={() => { setSearch(""); setStatus(""); }}
                />
            )}

            <OrderList
                items={items}
                isLoading={loading}
                viewMode={orderViewMode}
                onView={(id) => setDrawer({ mode: "view", id })}
                onEdit={(id) => setDrawer({ mode: "edit", id })}
                onConfirm={(id) => setConfirmId(id)}
                onCancel={(id) => setCancelId(id)}
                emptyAction={<button className="sls-btn sls-btn-primary" onClick={() => setDrawer({ mode: "create", id: null })}>Create First Order</button>}
            />

            <SalesDrawer isOpen={drawer.mode === "create"} onClose={closeDrawer} title="Create Order" size="lg">
                <OrderCreateForm tenantSlug={tenantSlug} onSuccess={() => { closeDrawer(); fetchAll(filters as never); }} onCancel={closeDrawer} />
            </SalesDrawer>

            <SalesDrawer isOpen={drawer.mode === "view"} onClose={closeDrawer} title="Order Details" size="lg">
                {detailLoading ? <div className="sls-text-muted">Loading order...</div> : detail ? <OrderDetailPlaceholder /> : null}
            </SalesDrawer>

            {confirmId && (
                <OrderConfirmDialog tenantSlug={tenantSlug} orderId={confirmId} isOpen onClose={() => setConfirmId(null)} onSuccess={() => { setConfirmId(null); fetchAll(filters as never); }} />
            )}

            {cancelId && (
                <OrderCancelDialog tenantSlug={tenantSlug} orderId={cancelId} isOpen onClose={() => setCancelId(null)} onSuccess={() => { setCancelId(null); fetchAll(filters as never); }} />
            )}
        </div>
    );
};

const OrderDetailPlaceholder = () => <div className="sls-text-muted">Order details loading...</div>;

export default OrdersPage;

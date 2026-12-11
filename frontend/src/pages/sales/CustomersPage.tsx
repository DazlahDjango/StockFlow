// frontend/src/pages/sales/CustomersPage.tsx

import { useCallback, useEffect, useMemo, useState } from "react";
import { Plus } from "lucide-react";
import { useSalesContext } from "@/contexts/sales";
import { useCustomers } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer, SalesFilterBar } from "@/components/sales/common";
import { CustomerList, CustomerFilters, CustomerCreateForm, CustomerDetail, CustomerEditForm, CustomerBlacklistDialog } from "@/components/sales/customers";
import type { CustomerStatus } from "@/types/sales";

export const CustomersPage = () => {
    const { tenantSlug, orderViewMode } = useSalesContext();
    const { items, loading, fetchAll, clear, detail, detailLoading } = useCustomers(tenantSlug);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState<CustomerStatus | "">("");
    const [viewMode, setViewMode] = useState<"grid" | "table">(orderViewMode);

    const [drawer, setDrawer] = useState<{ mode: "create" | "view" | "edit" | null; id: string | null }>({ mode: null, id: null });
    const [blacklistId, setBlacklistId] = useState<string | null>(null);

    const filters = useMemo(() => ({ search: search || undefined, status: status ? [status] : undefined }), [search, status]);

    useEffect(() => { fetchAll(filters).catch(() => undefined); }, [fetchAll, filters]);

    const closeDrawer = useCallback(() => { setDrawer({ mode: null, id: null }); clear(); }, [clear]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader
                title="Customers"
                description="Manage customer profiles, tiers, and contact information"
                actions={
                    <button className="sls-btn sls-btn-primary" onClick={() => setDrawer({ mode: "create", id: null })}>
                        <Plus size={16} /> New Customer
                    </button>
                }
            />

            <CustomerFilters
                searchTerm={search}
                onSearchChange={setSearch}
                statusFilter={status}
                onStatusChange={(value) => setStatus(
                    value === "active" || value === "inactive" || value === "suspended" || value === "blacklisted" || value === "prospect"
                        ? value
                        : "",
                )}
                viewMode={viewMode}
                onViewModeChange={setViewMode}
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

            <CustomerList
                items={items}
                isLoading={loading}
                viewMode={viewMode}
                onView={(id) => setDrawer({ mode: "view", id })}
                onEdit={(id) => setDrawer({ mode: "edit", id })}
                onBlacklist={(id) => setBlacklistId(id)}
                emptyAction={<button className="sls-btn sls-btn-primary" onClick={() => setDrawer({ mode: "create", id: null })}>Add First Customer</button>}
            />

            <SalesDrawer
                isOpen={drawer.mode === "create"}
                onClose={closeDrawer}
                title="Create Customer"
                size="md"
            >
                <CustomerCreateForm tenantSlug={tenantSlug} onSuccess={() => { closeDrawer(); fetchAll(filters); }} onCancel={closeDrawer} />
            </SalesDrawer>

            <SalesDrawer
                isOpen={drawer.mode === "view"}
                onClose={closeDrawer}
                title="Customer Details"
                size="md"
            >
                {detailLoading ? <div className="sls-text-muted">Loading customer...</div> : detail ? (
                    <CustomerDetail customer={detail} onEdit={() => setDrawer({ mode: "edit", id: detail.id })} onBack={closeDrawer} />
                ) : null}
            </SalesDrawer>

            <SalesDrawer
                isOpen={drawer.mode === "edit"}
                onClose={closeDrawer}
                title="Edit Customer"
                size="md"
            >
                {detail ? (
                    <CustomerEditForm tenantSlug={tenantSlug} customer={detail} onSuccess={() => { closeDrawer(); fetchAll(filters); }} onCancel={closeDrawer} />
                ) : null}
            </SalesDrawer>

            {blacklistId && (
                <CustomerBlacklistDialog
                    tenantSlug={tenantSlug}
                    customerId={blacklistId}
                    isOpen={!!blacklistId}
                    onClose={() => setBlacklistId(null)}
                    onSuccess={() => { setBlacklistId(null); fetchAll(filters); }}
                />
            )}
        </div>
    );
};

export default CustomersPage;
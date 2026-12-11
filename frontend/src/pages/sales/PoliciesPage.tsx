// frontend/src/pages/sales/PoliciesPage.tsx

import { useEffect, useState } from "react";
import { useSalesContext } from "@/contexts/sales";
import { useSalesPolicies } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer } from "@/components/sales/common";
import { PolicyList, PolicyFilters, PolicyDetail, PolicyEditForm } from "@/components/sales/policies";

export const PoliciesPage = () => {
    const { tenantSlug, orderViewMode } = useSalesContext();
    const { items, loading, fetchAll } = useSalesPolicies(tenantSlug);
    const [search, setSearch] = useState("");
    const [group, setGroup] = useState("");
    const [viewMode, setViewMode] = useState<"grid" | "table">(orderViewMode);
    const [viewId, setViewId] = useState<string | null>(null);
    const [editId, setEditId] = useState<string | null>(null);

    useEffect(() => { fetchAll({ search: search || undefined, group: group || undefined }).catch(() => undefined); }, [fetchAll, search, group]);

    const viewing = viewId ? items.find((p) => p.id === viewId) : null;

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Sales Policies" description="Configure reservation, approval, and workflow rules" />
            <PolicyFilters searchTerm={search} onSearchChange={setSearch} groupFilter={group} onGroupChange={setGroup} viewMode={viewMode} onViewModeChange={setViewMode} />
            <PolicyList items={items} isLoading={loading} viewMode={viewMode} onView={setViewId} onEdit={setEditId} />
            <SalesDrawer isOpen={!!viewId} onClose={() => setViewId(null)} title="Policy Details" size="lg">
                {viewing ? <PolicyDetail policy={viewing as never} onBack={() => setViewId(null)} onEdit={() => { setEditId(viewing.id); setViewId(null); }} /> : null}
            </SalesDrawer>
            <SalesDrawer isOpen={!!editId} onClose={() => setEditId(null)} title="Edit Policy" size="lg">
                {editId && (
                    <PolicyEditForm
                        tenantSlug={tenantSlug}
                        policy={items.find((p) => p.id === editId) as never}
                        onSuccess={() => { setEditId(null); fetchAll({}).catch(() => undefined); }}
                        onCancel={() => setEditId(null)}
                    />
                )}
            </SalesDrawer>
        </div>
    );
};

export default PoliciesPage;
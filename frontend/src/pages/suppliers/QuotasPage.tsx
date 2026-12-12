// frontend/src/pages/suppliers/QuotasPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierQuotas } from "@/hooks/suppliers";
import { QuotaList, QuotaLimitForm, QuotaResetDialog } from "@/components/suppliers/quotas";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierQuota } from "@/types/suppliers";

const QuotasPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { items, loading, setLimit, reset } = useSupplierQuotas(tenantSlug);

    const [editingQuota, setEditingQuota] = useState<SupplierQuota | null>(null);
    const [resettingQuota, setResettingQuota] = useState<SupplierQuota | null>(null);

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Quotas" }
            ]} />
            <div className="sup-page__header">
                <div>
                    <h1 className="sup-page__title">Supplier Quotas</h1>
                    <p className="sup-page__desc">Monitor and manage resource limits for the supplier module.</p>
                </div>
            </div>

            <QuotaList
                quotas={items}
                loading={loading}
                onEditLimit={setEditingQuota}
                onReset={setResettingQuota}
            />

            {editingQuota && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Update Quota Limit</h3>
                        <QuotaLimitForm
                            quota={editingQuota}
                            onSubmit={async (limit) => {
                                await setLimit(editingQuota.key, limit);
                                setEditingQuota(null);
                            }}
                            onCancel={() => setEditingQuota(null)}
                        />
                    </div>
                </div>
            )}

            <QuotaResetDialog
                quota={resettingQuota}
                isOpen={!!resettingQuota}
                onClose={() => setResettingQuota(null)}
                onConfirm={async () => {
                    await reset(resettingQuota!.key);
                    setResettingQuota(null);
                }}
            />
        </div>
    );
};

export default QuotasPage;
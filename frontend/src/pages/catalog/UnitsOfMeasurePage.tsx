// frontend/src/pages/catalog/UnitsOfMeasurePage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useUnitOfMeasure } from "@/hooks/catalog";
import {
    UnitOfMeasureList,
    UnitOfMeasureFilters,
    UnitOfMeasureCreateForm,
    UnitOfMeasureEditForm,
    UnitOfMeasureDeleteDialog
} from "@/components/catalog/unitsOfMeasure";
import { Plus } from "lucide-react";
import type { UnitOfMeasure } from "@/types/catalog";

export const UnitsOfMeasurePage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { items, loading, fetchList } = useUnitOfMeasure(tenantSlug);

    const [filters, setFilters] = useState<any>({});
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingUom, setEditingUom] = useState<UnitOfMeasure | null>(null);
    const [deletingUom, setDeletingUom] = useState<UnitOfMeasure | null>(null);

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Units of Measure</h1>
                    <p className="cat-text-secondary">Define how your products are measured (e.g., kg, pcs, box).</p>
                </div>
                <button className="cat-btn cat-btn-primary" onClick={() => setIsCreateOpen(true)}>
                    <Plus size={16} /> Add UoM
                </button>
            </header>

            <UnitOfMeasureFilters filters={filters} onChange={setFilters} onClear={() => { setFilters({}); fetchList({}); }} />

            {loading ? <div>Loading...</div> : <UnitOfMeasureList units={items} onEdit={setEditingUom} onDelete={setDeletingUom} />}

            {/* Modals */}
            {isCreateOpen && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Create Unit of Measure</h2>
                        <UnitOfMeasureCreateForm
                            tenantSlug={tenantSlug}
                            onSuccess={() => { setIsCreateOpen(false); fetchList(); }}
                            onCancel={() => setIsCreateOpen(false)}
                        />
                    </div>
                </div>
            )}

            {editingUom && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Edit Unit of Measure</h2>
                        <UnitOfMeasureEditForm
                            tenantSlug={tenantSlug}
                            uom={editingUom}
                            onSuccess={() => { setEditingUom(null); fetchList(); }}
                            onCancel={() => setEditingUom(null)}
                        />
                    </div>
                </div>
            )}

            <UnitOfMeasureDeleteDialog
                tenantSlug={tenantSlug}
                uom={deletingUom}
                isOpen={!!deletingUom}
                onClose={() => setDeletingUom(null)}
                onSuccess={() => fetchList()}
            />
        </main>
    );
};

export default UnitsOfMeasurePage;
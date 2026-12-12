// frontend/src/pages/suppliers/SupplierEditPage.tsx

import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierDetail, useSuppliers } from "@/hooks/suppliers";
import { SupplierEditForm } from "@/components/suppliers/suppliers";
import { SupplierBreadcrumbs, SupplierLoadingSkeleton } from "@/components/suppliers/common";
import type { SupplierUpdatePayload } from "@/types/suppliers";

const SupplierEditPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const navigate = useNavigate();
    const supplierId = Number(id);

    const { detail: supplier, loading } = useSupplierDetail(tenantSlug, supplierId);
    const { update } = useSuppliers(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleSubmit = async (payload: SupplierUpdatePayload) => {
        setIsSubmitting(true);
        try {
            await update(supplierId, payload);
            navigate("..");
        } catch (error) {
            console.error(error);
            setIsSubmitting(false);
        }
    };

    if (loading && !supplier) return <SupplierLoadingSkeleton type="table" rows={5} />;
    if (!supplier) return <div className="sup-empty">Supplier not found.</div>;

    return (
        <div className="sup-page sup-page--narrow">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: supplier.name, path: `/suppliers/${id}` },
                { label: "Edit" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Edit {supplier.name}</h1>
            </div>
            <div className="sup-panel">
                <SupplierEditForm
                    initialData={supplier}
                    onSubmit={handleSubmit}
                    onCancel={() => navigate("..")}
                    isSubmitting={isSubmitting}
                />
            </div>
        </div>
    );
};

export default SupplierEditPage;
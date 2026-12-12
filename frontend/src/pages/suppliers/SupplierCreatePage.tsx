// frontend/src/pages/suppliers/SupplierCreatePage.tsx

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSuppliers } from "@/hooks/suppliers";
import { SupplierCreateForm } from "@/components/suppliers/suppliers";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierCreatePayload } from "@/types/suppliers";

const SupplierCreatePage = () => {
    const tenantSlug = useTenantSlug() || "";
    const navigate = useNavigate();
    const { create } = useSuppliers(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleSubmit = async (payload: SupplierCreatePayload) => {
        setIsSubmitting(true);
        try {
            await create(payload);
            navigate("..");
        } catch (error) {
            console.error(error);
            setIsSubmitting(false);
        }
    };

    return (
        <div className="sup-page sup-page--narrow">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Create New" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Add New Supplier</h1>
            </div>
            <div className="sup-panel">
                <SupplierCreateForm
                    onSubmit={handleSubmit}
                    isSubmitting={isSubmitting}
                />
            </div>
        </div>
    );
};

export default SupplierCreatePage;
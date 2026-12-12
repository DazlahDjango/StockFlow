// frontend/src/pages/suppliers/SupplierDetailPage.tsx

import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierDetail } from "@/hooks/suppliers";
import { SupplierDetail, SupplierOverviewTab, SupplierDeleteDialog, SupplierLifecycleDialog } from "@/components/suppliers/suppliers";
import { SupplierLoadingSkeleton, SupplierBreadcrumbs } from "@/components/suppliers/common";

const SupplierDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const navigate = useNavigate();
    const supplierId = Number(id);

    const { detail: supplier, loading, archive } = useSupplierDetail(tenantSlug, supplierId);
    const [isDeleteOpen, setIsDeleteOpen] = useState(false);
    const [isLifecycleOpen, setIsLifecycleOpen] = useState(false);

    if (loading && !supplier) {
        return <SupplierLoadingSkeleton type="card" rows={2} />;
    }

    if (!supplier) {
        return <div className="sup-empty">Supplier not found.</div>;
    }

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: supplier.name }
            ]} />

            <SupplierDetail
                supplier={supplier}
                onEditClick={() => navigate("edit")}
                onMenuClick={() => setIsLifecycleOpen(true)}
                onPreferredToggle={() => { }}
            >
                <SupplierOverviewTab supplier={supplier} />
            </SupplierDetail>

            <SupplierLifecycleDialog
                supplier={supplier}
                isOpen={isLifecycleOpen}
                onClose={() => setIsLifecycleOpen(false)}
                onAction={async (action) => {
                    if (action === "archive") await archive();
                    setIsLifecycleOpen(false);
                }}
            />

            <SupplierDeleteDialog
                supplier={supplier as any}
                isOpen={isDeleteOpen}
                onClose={() => setIsDeleteOpen(false)}
                onConfirm={async () => {
                    await archive(); // Assuming soft delete for now
                    navigate("/suppliers");
                }}
            />
        </div>
    );
};

export default SupplierDetailPage;
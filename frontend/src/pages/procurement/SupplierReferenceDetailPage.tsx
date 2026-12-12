import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { useSupplierOrderReferences } from "@/hooks/procurement";
import { SupplierReferenceDeleteDialog, SupplierReferenceDetail } from "@/components/procurement/supplierReferences";

export const SupplierReferenceDetailPage = () => {
    const navigate = useNavigate();
    const { referenceId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const { remove } = useSupplierOrderReferences();
    const [deleteOpen, setDeleteOpen] = useState(false);
    const base = `/t/${tenantSlug}/procurement/supplier-references`;

    const handleDelete = async () => {
        try {
            await remove(tenantSlug, referenceId);
            setDeleteOpen(false);
            navigate(base);
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <>
            <SupplierReferenceDetail
                referenceId={referenceId}
                onEdit={() => navigate(`${base}/${referenceId}/edit`)}
                onDelete={() => setDeleteOpen(true)}
            />
            <SupplierReferenceDeleteDialog open={deleteOpen} onConfirm={handleDelete} onCancel={() => setDeleteOpen(false)} />
        </>
    );
};

export default SupplierReferenceDetailPage;
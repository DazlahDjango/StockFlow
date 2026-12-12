import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { SupplierReferenceEditForm } from "@/components/procurement/supplierReferences";

export const SupplierReferenceEditPage = () => {
    const navigate = useNavigate();
    const { referenceId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/supplier-references`;
    return (
        <SupplierReferenceEditForm
            tenantSlug={tenantSlug}
            referenceId={referenceId}
            onSaved={() => navigate(`${base}/${referenceId}`)}
            onCancel={() => navigate(`${base}/${referenceId}`)}
        />
    );
};

export default SupplierReferenceEditPage;
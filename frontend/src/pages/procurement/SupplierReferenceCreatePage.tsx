import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { SupplierReferenceCreateForm } from "@/components/procurement/supplierReferences";

export const SupplierReferenceCreatePage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/supplier-references`;
    return (
        <SupplierReferenceCreateForm
            tenantSlug={tenantSlug}
            onCreated={(id) => navigate(`${base}/${id}`)}
            onCancel={() => navigate(base)}
        />
    );
};

export default SupplierReferenceCreatePage;
import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { SupplierReferenceList } from "@/components/procurement/supplierReferences";

export const SupplierReferencesPage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    return (
        <SupplierReferenceList
            onCreate={() => navigate(`/t/${tenantSlug}/procurement/supplier-references/new`)}
        />
    );
};

export default SupplierReferencesPage;
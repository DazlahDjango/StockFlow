import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { PurchaseRequestCreateForm } from "@/components/procurement/purchaseRequests";

export const PurchaseRequestCreatePage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/requests`;
    return (
        <PurchaseRequestCreateForm
            tenantSlug={tenantSlug}
            onCreated={(id) => navigate(`${base}/${id}`)}
            onCancel={() => navigate(base)}
        />
    );
};

export default PurchaseRequestCreatePage;
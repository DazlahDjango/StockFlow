import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { PurchaseRequestEditForm } from "@/components/procurement/purchaseRequests";

export const PurchaseRequestEditPage = () => {
    const navigate = useNavigate();
    const { requestId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/requests`;
    return (
        <PurchaseRequestEditForm
            tenantSlug={tenantSlug}
            requestId={requestId}
            onSaved={() => navigate(`${base}/${requestId}`)}
            onCancel={() => navigate(`${base}/${requestId}`)}
        />
    );
};

export default PurchaseRequestEditPage;
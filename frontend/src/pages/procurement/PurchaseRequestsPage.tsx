import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { PurchaseRequestList } from "@/components/procurement/purchaseRequests";

export const PurchaseRequestsPage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    return (
        <PurchaseRequestList
            onCreate={() => navigate(`/t/${tenantSlug}/procurement/requests/new`)}
        />
    );
};

export default PurchaseRequestsPage;
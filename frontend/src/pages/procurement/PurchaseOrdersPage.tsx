import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { PurchaseOrderList } from "@/components/procurement/purchaseOrders";

export const PurchaseOrdersPage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    return (
        <PurchaseOrderList
            onCreate={() => navigate(`/t/${tenantSlug}/procurement/orders/new`)}
        />
    );
};

export default PurchaseOrdersPage;
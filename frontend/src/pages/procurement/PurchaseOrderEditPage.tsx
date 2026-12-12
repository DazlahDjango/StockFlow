import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { PurchaseOrderEditForm } from "@/components/procurement/purchaseOrders";

export const PurchaseOrderEditPage = () => {
    const navigate = useNavigate();
    const { orderId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/orders`;
    return (
        <PurchaseOrderEditForm
            tenantSlug={tenantSlug}
            orderId={orderId}
            onSaved={() => navigate(`${base}/${orderId}`)}
            onCancel={() => navigate(`${base}/${orderId}`)}
        />
    );
};

export default PurchaseOrderEditPage;
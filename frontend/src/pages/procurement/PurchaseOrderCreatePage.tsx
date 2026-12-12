import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { PurchaseOrderCreateForm } from "@/components/procurement/purchaseOrders";

export const PurchaseOrderCreatePage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/orders`;
    return (
        <PurchaseOrderCreateForm
            tenantSlug={tenantSlug}
            onCreated={(id) => navigate(`${base}/${id}`)}
            onCancel={() => navigate(base)}
        />
    );
};

export default PurchaseOrderCreatePage;
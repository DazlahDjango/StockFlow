// frontend/src/pages/sales/OrderCreatePage.tsx

import { useNavigate } from "react-router-dom";
import { useSalesContext } from "@/contexts/sales";
import { SalesPageHeader } from "@/components/sales/common";
import { OrderCreateForm } from "@/components/sales/orders";

export const OrderCreatePage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useSalesContext();

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Create Order" description="Build a new sales order" breadcrumbs={<button className="sls-btn-text" onClick={() => navigate("/sales/orders")}>← Back to Orders</button>} />
            <div className="sls-card">
                <OrderCreateForm tenantSlug={tenantSlug} onSuccess={() => navigate("/sales/orders")} onCancel={() => navigate("/sales/orders")} />
            </div>
        </div>
    );
};

export default OrderCreatePage;
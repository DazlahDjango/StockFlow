// frontend/src/pages/sales/OrderDetailPage.tsx

import { useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useSalesContext } from "@/contexts/sales";
import { useOrders } from "@/hooks/sales";
import { SalesPageHeader, SalesSkeleton } from "@/components/sales/common";
import { OrderTotalsPanel, OrderTimelinePanel, OrderPendingAvailabilityPanel, OrderAllowedTransitionsPanel, OrderLineTable } from "@/components/sales/orders";

export const OrderDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { tenantSlug } = useSalesContext();
    const { detail, detailLoading, fetchOne } = useOrders(tenantSlug);

    useEffect(() => { if (id) fetchOne(id).catch(() => undefined); }, [id, fetchOne]);

    if (detailLoading) return <SalesSkeleton variant="detail" />;
    if (!detail) return <div className="sls-text-muted">Order not found.</div>;

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title={detail.order_number} description={`Customer: ${detail.customer_name || "N/A"}`} breadcrumbs={<button className="sls-btn-text" onClick={() => navigate("/sales/orders")}>← Back to Orders</button>} />
            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-flex-col sls-gap-4">
                    <OrderTotalsPanel order={detail} />
                    <OrderPendingAvailabilityPanel rows={null} />
                    <OrderAllowedTransitionsPanel transitions={null} />
                </div>
                <div className="sls-flex-col sls-gap-4">
                    <OrderTimelinePanel order={detail} />
                </div>
            </div>
            <div className="sls-card sls-mt-6">
                <h3 className="sls-card-title">Order Lines</h3>
                <OrderLineTable lines={detail.lines || []} />
            </div>
        </div>
    );
};

export default OrderDetailPage;
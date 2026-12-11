// frontend/src/pages/sales/FulfilmentDetailPage.tsx

import { useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useSalesContext } from "@/contexts/sales";
import { useFulfilments } from "@/hooks/sales";
import { SalesPageHeader, SalesSkeleton } from "@/components/sales/common";
import { FulfilmentDetail } from "@/components/sales/fulfilments";

export const FulfilmentDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { tenantSlug } = useSalesContext();
    const { detail, fetchOne } = useFulfilments(tenantSlug);

    useEffect(() => { if (id) fetchOne(id).catch(() => undefined); }, [id, fetchOne]);

    if (!detail) return <SalesSkeleton variant="detail" />;

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title={detail.fulfilment_number} description={`Order: ${detail.order_id}`} breadcrumbs={<button className="sls-btn-text" onClick={() => navigate("/sales/fulfilments")}>← Back</button>} />
            <FulfilmentDetail fulfilment={detail} onBack={() => navigate("/sales/fulfilments")} onRefresh={() => id && fetchOne(id).catch(() => undefined)} />
        </div>
    );
};

export default FulfilmentDetailPage;
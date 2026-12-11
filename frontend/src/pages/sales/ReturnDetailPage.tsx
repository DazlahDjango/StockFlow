// frontend/src/pages/sales/ReturnDetailPage.tsx

import { useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useSalesContext } from "@/contexts/sales";
import { useReturns } from "@/hooks/sales";
import { SalesPageHeader, SalesSkeleton } from "@/components/sales/common";
import { ReturnDetail } from "@/components/sales/returns";

export const ReturnDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { tenantSlug } = useSalesContext();
    const { detail, fetchOne } = useReturns(tenantSlug);

    useEffect(() => { if (id) fetchOne(id).catch(() => undefined); }, [id, fetchOne]);

    if (!detail) return <SalesSkeleton variant="detail" />;

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title={detail.return_number} description={`Order: ${detail.order_id}`} breadcrumbs={<button className="sls-btn-text" onClick={() => navigate("/sales/returns")}>← Back</button>} />
            <ReturnDetail tenantSlug={tenantSlug} returnOrder={detail} onBack={() => navigate("/sales/returns")} onRefresh={() => id && fetchOne(id).catch(() => undefined)} />
        </div>
    );
};

export default ReturnDetailPage;
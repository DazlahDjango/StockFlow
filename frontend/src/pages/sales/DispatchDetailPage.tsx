// frontend/src/pages/sales/DispatchDetailPage.tsx

import { useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useSalesContext } from "@/contexts/sales";
import { useDispatches } from "@/hooks/sales";
import { SalesPageHeader, SalesSkeleton } from "@/components/sales/common";
import { DispatchDetail } from "@/components/sales/dispatches";

export const DispatchDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { tenantSlug } = useSalesContext();
    const { detail, fetchOne } = useDispatches(tenantSlug);

    useEffect(() => { if (id) fetchOne(id).catch(() => undefined); }, [id, fetchOne]);

    if (!detail) return <SalesSkeleton variant="detail" />;

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title={detail.dispatch_number} description={`Order: ${detail.order_id}`} breadcrumbs={<button className="sls-btn-text" onClick={() => navigate("/sales/dispatches")}>← Back</button>} />
            <DispatchDetail dispatch={detail} onBack={() => navigate("/sales/dispatches")} onRefresh={() => id && fetchOne(id).catch(() => undefined)} />
        </div>
    );
};

export default DispatchDetailPage;
import { useNavigate, useSearchParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { GoodsReceiptCreateForm } from "@/components/procurement/goodsReceipts";

export const GoodsReceiptCreatePage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const [searchParams] = useSearchParams();
    const orderId = searchParams.get("order") ?? "";
    const base = `/t/${tenantSlug}/procurement/receipts`;

    if (!orderId) {
        return (
            <section className="proc-page">
                <p className="proc-detail__error">A purchase order must be selected to create a receipt.</p>
                <button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/orders`)}>Go to purchase orders</button>
            </section>
        );
    }

    return (
        <GoodsReceiptCreateForm
            tenantSlug={tenantSlug}
            orderId={orderId}
            onCreated={(id) => navigate(`${base}/${id}`)}
            onCancel={() => navigate(`/t/${tenantSlug}/procurement/orders/${orderId}`)}
        />
    );
};

export default GoodsReceiptCreatePage;
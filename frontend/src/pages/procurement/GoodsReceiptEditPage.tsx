import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { GoodsReceiptEditForm } from "@/components/procurement/goodsReceipts";

export const GoodsReceiptEditPage = () => {
    const navigate = useNavigate();
    const { receiptId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/receipts`;
    return (
        <GoodsReceiptEditForm
            tenantSlug={tenantSlug}
            receiptId={receiptId}
            onSaved={() => navigate(`${base}/${receiptId}`)}
            onCancel={() => navigate(`${base}/${receiptId}`)}
        />
    );
};

export default GoodsReceiptEditPage;
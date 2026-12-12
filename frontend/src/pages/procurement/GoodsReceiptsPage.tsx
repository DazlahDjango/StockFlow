import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { GoodsReceiptList } from "@/components/procurement/goodsReceipts";

export const GoodsReceiptsPage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    return (
        <GoodsReceiptList
            onCreate={() => navigate(`/t/${tenantSlug}/procurement/receipts/new`)}
        />
    );
};

export default GoodsReceiptsPage;
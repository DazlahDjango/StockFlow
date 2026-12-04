import { useParams } from "react-router-dom";
import { WarehouseDetail } from "@/components/warehouse/warehouses";

export const WarehouseDetailPage = () => {
    const { tenant_slug } = useParams<{ tenant_slug: string }>();
    if (!tenant_slug) return null;

    return <WarehouseDetail slug={tenant_slug} />;
};

export default WarehouseDetailPage;
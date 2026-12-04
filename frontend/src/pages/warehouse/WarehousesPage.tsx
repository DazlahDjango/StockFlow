import { useParams } from "react-router-dom";
import { WarehouseList } from "@/components/warehouse/warehouses";

export const WarehousesPage = () => {
    const { tenant_slug } = useParams<{ tenant_slug: string }>();
    if (!tenant_slug) return null;

    return <WarehouseList slug={tenant_slug} />;
};

export default WarehousesPage;
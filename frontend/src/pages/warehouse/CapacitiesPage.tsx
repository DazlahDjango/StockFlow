import { useParams } from "react-router-dom";
import { CapacityList } from "@/components/warehouse/capacity";

export const CapacitiesPage = () => {
    const { tenant_slug, warehouseId } = useParams<{ tenant_slug: string; warehouseId: string }>();
    if (!tenant_slug || !warehouseId) return null;

    return <CapacityList slug={tenant_slug} warehouseId={warehouseId} />;
};

export default CapacitiesPage;
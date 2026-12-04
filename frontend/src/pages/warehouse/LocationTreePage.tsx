import { useParams } from "react-router-dom";
import { LocationTreeList } from "@/components/warehouse/locations";

export const LocationTreePage = () => {
    const { tenant_slug, warehouseId } = useParams<{ tenant_slug: string; warehouseId: string }>();
    if (!tenant_slug || !warehouseId) return null;

    return <LocationTreeList slug={tenant_slug} warehouseId={warehouseId} />;
};

export default LocationTreePage;
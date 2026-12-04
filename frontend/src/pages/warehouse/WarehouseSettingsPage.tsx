import { useParams } from "react-router-dom";
import { SettingsView } from "@/components/warehouse/settings";

export const WarehouseSettingsPage = () => {
    const { tenant_slug, warehouseId } = useParams<{ tenant_slug: string; warehouseId: string }>();
    if (!tenant_slug || !warehouseId) return null;

    return <SettingsView slug={tenant_slug} warehouseId={warehouseId} />;
};

export default WarehouseSettingsPage;
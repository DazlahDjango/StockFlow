import { useParams } from "react-router-dom";
import { AssignmentList } from "@/components/warehouse/assignments";

export const AssignmentsPage = () => {
    const { tenant_slug, warehouseId } = useParams<{ tenant_slug: string; warehouseId: string }>();
    if (!tenant_slug || !warehouseId) return null;

    return <AssignmentList slug={tenant_slug} warehouseId={warehouseId} />;
};

export default AssignmentsPage;
import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { SequenceCreateForm } from "@/components/procurement/sequences";

export const SequenceCreatePage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/sequences`;
    return (
        <SequenceCreateForm
            tenantSlug={tenantSlug}
            onCreated={(id) => navigate(`${base}/${id}`)}
            onCancel={() => navigate(base)}
        />
    );
};

export default SequenceCreatePage;
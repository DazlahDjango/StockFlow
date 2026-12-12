import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { SequenceEditForm } from "@/components/procurement/sequences";

export const SequenceEditPage = () => {
    const navigate = useNavigate();
    const { sequenceId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const base = `/t/${tenantSlug}/procurement/sequences`;
    return (
        <SequenceEditForm
            tenantSlug={tenantSlug}
            sequenceId={sequenceId}
            onSaved={() => navigate(`${base}/${sequenceId}`)}
            onCancel={() => navigate(`${base}/${sequenceId}`)}
        />
    );
};

export default SequenceEditPage;
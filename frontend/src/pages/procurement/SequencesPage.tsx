import { useNavigate } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { SequenceList } from "@/components/procurement/sequences";

export const SequencesPage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    return (
        <SequenceList
            onCreate={() => navigate(`/t/${tenantSlug}/procurement/sequences/new`)}
        />
    );
};

export default SequencesPage;
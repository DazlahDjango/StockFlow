import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { useSequences } from "@/hooks/procurement";
import { SequenceDeleteDialog, SequenceDetail } from "@/components/procurement/sequences";

export const SequenceDetailPage = () => {
    const navigate = useNavigate();
    const { sequenceId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const { remove } = useSequences();
    const [deleteOpen, setDeleteOpen] = useState(false);
    const base = `/t/${tenantSlug}/procurement/sequences`;

    const handleDelete = async () => {
        try {
            await remove(tenantSlug, sequenceId);
            setDeleteOpen(false);
            navigate(base);
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <>
            <SequenceDetail
                sequenceId={sequenceId}
                onEdit={() => navigate(`${base}/${sequenceId}/edit`)}
                onDelete={() => setDeleteOpen(true)}
            />
            <SequenceDeleteDialog open={deleteOpen} onConfirm={handleDelete} onCancel={() => setDeleteOpen(false)} />
        </>
    );
};

export default SequenceDetailPage;
import { useState } from "react";
import { useAssignments } from "@/hooks/warehouse/useAssignments";
import WarehouseConfirmDialog from "../common/WarehouseConfirmDialog";
import type { Assignment } from "@/types/warehouse";

interface AssignmentRevokeDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    assignment: Assignment | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const AssignmentRevokeDialog = ({ isOpen, slug, warehouseId, assignment, onClose, onSuccess }: AssignmentRevokeDialogProps) => {
    const { revoke, submitting } = useAssignments(slug, warehouseId, false);
    const [reason, setReason] = useState("");

    const handleRevoke = async () => {
        if (!assignment) return;
        try {
            await revoke(assignment.id, reason);
            onSuccess();
        } catch (err) { }
    };

    return (
        <WarehouseConfirmDialog
            isOpen={isOpen && !!assignment}
            title="Revoke Assignment"
            description={`Are you sure you want to permanently revoke ${assignment?.user_name || assignment?.user_email} from this warehouse? This action cannot be undone.`}
            confirmLabel="Revoke Access"
            isDestructive={true}
            onConfirm={handleRevoke}
            onCancel={onClose}
            loading={submitting}
        />
    );
};

export default AssignmentRevokeDialog;
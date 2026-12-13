import { type FC } from "react";
import { useReasons } from "@/hooks/inventory";
import type { StockMovementReason } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface ReasonDeleteDialogProps {
    tenantSlug: string;
    reason: StockMovementReason | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReasonDeleteDialog: FC<ReasonDeleteDialogProps> = ({ tenantSlug, reason, onClose, onSuccess }) => {
    const { remove, mutationLoading } = useReasons(tenantSlug);

    if (!reason) return null;

    const handleDelete = async () => {
        try {
            await remove(reason.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!reason}
            title="Delete Reason"
            description={`Are you sure you want to delete the reason "${reason.label}"? This action cannot be undone.`}
            confirmLabel="Delete Reason"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handleDelete}
            onCancel={onClose}
        />
    );
};

export default ReasonDeleteDialog;
import { type FC } from "react";
import { useReasons } from "@/hooks/inventory";
import type { StockMovementReason } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface ReasonToggleDialogProps {
    tenantSlug: string;
    reason: StockMovementReason | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReasonToggleDialog: FC<ReasonToggleDialogProps> = ({ tenantSlug, reason, onClose, onSuccess }) => {
    const { activate, deactivate, mutationLoading } = useReasons(tenantSlug);

    if (!reason) return null;

    const isActivating = !reason.is_active;

    const handleToggle = async () => {
        try {
            if (isActivating) {
                await activate(reason.id);
            } else {
                await deactivate(reason.id);
            }
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!reason}
            title={isActivating ? "Activate Reason" : "Deactivate Reason"}
            description={`Are you sure you want to ${isActivating ? "activate" : "deactivate"} "${reason.label}"?`}
            confirmLabel={isActivating ? "Activate" : "Deactivate"}
            isDestructive={!isActivating}
            isLoading={mutationLoading}
            onConfirm={handleToggle}
            onCancel={onClose}
        />
    );
};

export default ReasonToggleDialog;
import { type FC } from "react";
import { useAdjustments } from "@/hooks/inventory";
import type { StockAdjustment } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface AdjustmentRejectDialogProps {
    tenantSlug: string;
    adjustment: StockAdjustment | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const AdjustmentRejectDialog: FC<AdjustmentRejectDialogProps> = ({ tenantSlug, adjustment, onClose, onSuccess }) => {
    const { reject, mutationLoading } = useAdjustments(tenantSlug);

    if (!adjustment) return null;

    const handleReject = async () => {
        try {
            await reject(adjustment.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!adjustment}
            title="Reject Adjustment"
            description="Rejecting this adjustment will cancel the process and no stock will be moved. Proceed?"
            confirmLabel="Reject"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handleReject}
            onCancel={onClose}
        />
    );
};

export default AdjustmentRejectDialog;
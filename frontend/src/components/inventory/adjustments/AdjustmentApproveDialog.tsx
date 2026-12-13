import { type FC } from "react";
import { useAdjustments } from "@/hooks/inventory";
import type { StockAdjustment } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface AdjustmentApproveDialogProps {
    tenantSlug: string;
    adjustment: StockAdjustment | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const AdjustmentApproveDialog: FC<AdjustmentApproveDialogProps> = ({ tenantSlug, adjustment, onClose, onSuccess }) => {
    const { approve, mutationLoading } = useAdjustments(tenantSlug);

    if (!adjustment) return null;

    const handleApprove = async () => {
        try {
            await approve(adjustment.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!adjustment}
            title="Approve Adjustment"
            description="Approving this adjustment confirms the quantities and the reason. The adjustment will be ready to be posted to the ledger."
            confirmLabel="Approve"
            isDestructive={false}
            isLoading={mutationLoading}
            onConfirm={handleApprove}
            onCancel={onClose}
        />
    );
};

export default AdjustmentApproveDialog;
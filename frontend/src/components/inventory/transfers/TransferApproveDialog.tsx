import { type FC } from "react";
import { useTransfers } from "@/hooks/inventory";
import type { StockTransfer } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface TransferApproveDialogProps {
    tenantSlug: string;
    transfer: StockTransfer | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const TransferApproveDialog: FC<TransferApproveDialogProps> = ({ tenantSlug, transfer, onClose, onSuccess }) => {
    const { approve, mutationLoading } = useTransfers(tenantSlug);

    if (!transfer) return null;

    const handleApprove = async () => {
        try {
            await approve(transfer.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!transfer}
            title="Approve Transfer"
            description="Approving this transfer confirms the intent to move stock between the specified warehouses. Proceed?"
            confirmLabel="Approve"
            isDestructive={false}
            isLoading={mutationLoading}
            onConfirm={handleApprove}
            onCancel={onClose}
        />
    );
};

export default TransferApproveDialog;
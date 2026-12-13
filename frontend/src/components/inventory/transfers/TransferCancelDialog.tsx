import { type FC } from "react";
import { useTransfers } from "@/hooks/inventory";
import type { StockTransfer } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface TransferCancelDialogProps {
    tenantSlug: string;
    transfer: StockTransfer | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const TransferCancelDialog: FC<TransferCancelDialogProps> = ({ tenantSlug, transfer, onClose, onSuccess }) => {
    const { cancel, mutationLoading } = useTransfers(tenantSlug);

    if (!transfer) return null;

    const handleCancel = async () => {
        try {
            await cancel(transfer.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!transfer}
            title="Cancel Transfer"
            description="Are you sure you want to cancel this transfer? No stock will be moved."
            confirmLabel="Cancel Transfer"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handleCancel}
            onCancel={onClose}
        />
    );
};

export default TransferCancelDialog;
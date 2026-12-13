import { type FC } from "react";
import { useTransfers } from "@/hooks/inventory";
import type { StockTransfer } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";
import { v4 as uuidv4 } from "uuid";

interface TransferCompleteDialogProps {
    tenantSlug: string;
    transfer: StockTransfer | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const TransferCompleteDialog: FC<TransferCompleteDialogProps> = ({ tenantSlug, transfer, onClose, onSuccess }) => {
    const { complete, mutationLoading } = useTransfers(tenantSlug);

    if (!transfer) return null;

    const handleComplete = async () => {
        try {
            await complete(transfer.id, uuidv4());
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!transfer}
            title="Complete Transfer"
            description="Completing this transfer will deduct stock from the source warehouse and add it to the destination warehouse. This action is permanent."
            confirmLabel="Complete Transfer"
            isDestructive={false}
            isLoading={mutationLoading}
            onConfirm={handleComplete}
            onCancel={onClose}
        />
    );
};

export default TransferCompleteDialog;
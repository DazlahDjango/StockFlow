import { type FC } from "react";
import { useAdjustments } from "@/hooks/inventory";
import type { StockAdjustment } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";
import { v4 as uuidv4 } from "uuid";

interface AdjustmentPostDialogProps {
    tenantSlug: string;
    adjustment: StockAdjustment | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const AdjustmentPostDialog: FC<AdjustmentPostDialogProps> = ({ tenantSlug, adjustment, onClose, onSuccess }) => {
    const { post, mutationLoading } = useAdjustments(tenantSlug);

    if (!adjustment) return null;

    const handlePost = async () => {
        try {
            await post(adjustment.id, uuidv4());
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!adjustment}
            title="Post Adjustment"
            description="Posting this adjustment will permanently apply the quantity changes to the stock ledger. This action cannot be undone."
            confirmLabel="Post to Ledger"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handlePost}
            onCancel={onClose}
        />
    );
};

export default AdjustmentPostDialog;
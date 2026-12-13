import { type FC } from "react";
import { useCounts } from "@/hooks/inventory";
import type { StockCount } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";
import { v4 as uuidv4 } from "uuid";

interface CountPostDialogProps {
    tenantSlug: string;
    count: StockCount | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const CountPostDialog: FC<CountPostDialogProps> = ({ tenantSlug, count, onClose, onSuccess }) => {
    const { post, mutationLoading } = useCounts(tenantSlug);

    if (!count) return null;

    const handlePost = async () => {
        try {
            await post(count.id, uuidv4(), { note: "Posted from UI" });
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!count}
            title="Post Count Variance"
            description="Posting this count will apply the variance as stock adjustments to the ledger. This action is permanent."
            confirmLabel="Post to Ledger"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handlePost}
            onCancel={onClose}
        />
    );
};

export default CountPostDialog;
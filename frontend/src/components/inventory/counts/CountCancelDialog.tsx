import { type FC } from "react";
import { useCounts } from "@/hooks/inventory";
import type { StockCount } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface CountCancelDialogProps {
    tenantSlug: string;
    count: StockCount | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const CountCancelDialog: FC<CountCancelDialogProps> = ({ tenantSlug, count, onClose, onSuccess }) => {
    const { cancel, mutationLoading } = useCounts(tenantSlug);

    if (!count) return null;

    const handleCancel = async () => {
        try {
            await cancel(count.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!count}
            title="Cancel Count"
            description="Are you sure you want to cancel this count session? Any submitted quantities will be discarded."
            confirmLabel="Cancel Count"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handleCancel}
            onCancel={onClose}
        />
    );
};

export default CountCancelDialog;
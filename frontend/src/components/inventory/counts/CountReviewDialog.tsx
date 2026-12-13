import { type FC } from "react";
import { useCounts } from "@/hooks/inventory";
import type { StockCount } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface CountReviewDialogProps {
    tenantSlug: string;
    count: StockCount | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const CountReviewDialog: FC<CountReviewDialogProps> = ({ tenantSlug, count, onClose, onSuccess }) => {
    const { review, mutationLoading } = useCounts(tenantSlug);

    if (!count) return null;

    const handleReview = async () => {
        try {
            await review(count.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!count}
            title="Review Count"
            description="Reviewing this count confirms that the submitted quantities are accurate. Once reviewed, it can be posted to the ledger."
            confirmLabel="Review"
            isDestructive={false}
            isLoading={mutationLoading}
            onConfirm={handleReview}
            onCancel={onClose}
        />
    );
};

export default CountReviewDialog;
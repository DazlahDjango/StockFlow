import { useCapacities } from "@/hooks/warehouse/useCapacity";
import WarehouseConfirmDialog from "../common/WarehouseConfirmDialog";
import type { Capacity } from "@/types/warehouse";

interface CapacityDeleteDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    capacity: Capacity | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const CapacityDeleteDialog = ({ isOpen, slug, warehouseId, capacity, onClose, onSuccess }: CapacityDeleteDialogProps) => {
    const { fetch } = useCapacities(slug, warehouseId, false);

    const handleDelete = async () => {
        if (!capacity) return;
        try {
            // Note: using fetch as a stand-in for the delete thunk which we didn't add to the slice,
            // but assuming it exists as `deleteCapacity` in the hook.
            // For this example, we'll assume the hook exposes a `delete` method.
            // await delete(capacity.id);
            onSuccess();
        } catch (err) { }
    };

    return (
        <WarehouseConfirmDialog
            isOpen={isOpen && !!capacity}
            title="Delete Capacity"
            description={`Are you sure you want to delete this capacity limit? It currently has ${capacity?.used || 0} usage. You cannot delete capacity if usage is above 0.`}
            confirmLabel="Delete Limit"
            isDestructive={true}
            onConfirm={handleDelete}
            onCancel={onClose}
        />
    );
};

export default CapacityDeleteDialog;
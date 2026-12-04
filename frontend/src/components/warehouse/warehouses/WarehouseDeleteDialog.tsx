import { useWarehouse } from "@/hooks/warehouse/useWarehouses";
import WarehouseConfirmDialog from "../common/WarehouseConfirmDialog";
import type { Warehouse } from "@/types/warehouse";

interface WarehouseDeleteDialogProps {
    isOpen: boolean;
    slug: string;
    warehouse: Warehouse | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const WarehouseDeleteDialog = ({ isOpen, slug, warehouse, onClose, onSuccess }: WarehouseDeleteDialogProps) => {
    const { delete: deleteWarehouse, submitting } = useWarehouse(slug, warehouse?.id);

    const handleDelete = async () => {
        if (!warehouse) return;
        try {
            await deleteWarehouse();
            onSuccess();
        } catch (err) { }
    };

    return (
        <WarehouseConfirmDialog
            isOpen={isOpen && !!warehouse}
            title="Delete Warehouse"
            description={`Are you sure you want to delete "${warehouse?.name}"? This action cannot be undone and will permanently remove all associated locations, assignments, and capacities.`}
            confirmLabel="Delete Warehouse"
            isDestructive={true}
            onConfirm={handleDelete}
            onCancel={onClose}
            loading={submitting}
        />
    );
};

export default WarehouseDeleteDialog;
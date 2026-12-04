import { useLocation } from "@/hooks/warehouse/useLocations";
import WarehouseConfirmDialog from "../common/WarehouseConfirmDialog";
import type { Location } from "@/types/warehouse";

interface LocationDeleteDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    location: Location | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const LocationDeleteDialog = ({ isOpen, slug, warehouseId, location, onClose, onSuccess }: LocationDeleteDialogProps) => {
    const { update, submitting } = useLocation(slug, warehouseId, location?.id);

    const handleDelete = async () => {
        if (!location) return;
        try {
            // Typically locations use soft delete via update status, or a dedicated delete hook
            // Using update status as archive fallback if direct delete isn't provided
            await update({ status: "archived" });
            onSuccess();
        } catch (err) { }
    };

    return (
        <WarehouseConfirmDialog
            isOpen={isOpen && !!location}
            title="Archive Location"
            description={`Are you sure you want to archive "${location?.name}"? It will no longer be selectable for inventory operations.`}
            confirmLabel="Archive Location"
            isDestructive={true}
            onConfirm={handleDelete}
            onCancel={onClose}
            loading={submitting}
        />
    );
};

export default LocationDeleteDialog;
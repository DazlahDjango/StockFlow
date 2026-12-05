// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureDeleteDialog.tsx

import { useUnitOfMeasure } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { UnitOfMeasure } from "@/types/catalog";

export interface UnitOfMeasureDeleteDialogProps {
    tenantSlug: string;
    uom: UnitOfMeasure | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const UnitOfMeasureDeleteDialog = ({ tenantSlug, uom, isOpen, onClose, onSuccess }: UnitOfMeasureDeleteDialogProps) => {
    const { remove, deleting } = useUnitOfMeasure(tenantSlug);

    const handleConfirm = async () => {
        if (!uom) return;
        try {
            await remove(uom.id);
            onSuccess();
            onClose();
        } catch (err) {
            // Handled by middleware (e.g. if UoM is in use, backend throws 409)
        }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Delete Unit of Measure"
            description={`Are you sure you want to delete "${uom?.name}" (${uom?.code})? This cannot be undone if it is referenced by any products.`}
            confirmLabel="Delete UoM"
            isDestructive
            isLoading={deleting}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default UnitOfMeasureDeleteDialog;
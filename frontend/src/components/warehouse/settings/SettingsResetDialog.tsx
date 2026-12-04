import { useSettings } from "@/hooks/warehouse/useSettings";
import WarehouseConfirmDialog from "../common/WarehouseConfirmDialog";

interface SettingsResetDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    onClose: () => void;
    onSuccess: () => void;
}

export const SettingsResetDialog = ({ isOpen, slug, warehouseId, onClose, onSuccess }: SettingsResetDialogProps) => {
    const { reset, submitting } = useSettings(slug, warehouseId, false);

    const handleReset = async () => {
        try {
            await reset();
            onSuccess();
        } catch (err) { }
    };

    return (
        <WarehouseConfirmDialog
            isOpen={isOpen}
            title="Reset Settings to Default"
            description="Are you sure you want to reset all warehouse settings? This will revert policies, default locations, and custom JSON data back to the system defaults. This action cannot be undone."
            confirmLabel="Reset All Settings"
            isDestructive={true}
            onConfirm={handleReset}
            onCancel={onClose}
            loading={submitting}
        />
    );
};

export default SettingsResetDialog;
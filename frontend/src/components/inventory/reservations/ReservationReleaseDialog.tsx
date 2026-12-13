import { type FC } from "react";
import { useReservations } from "@/hooks/inventory";
import type { StockReservation } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface ReservationReleaseDialogProps {
    tenantSlug: string;
    reservation: StockReservation | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReservationReleaseDialog: FC<ReservationReleaseDialogProps> = ({ tenantSlug, reservation, onClose, onSuccess }) => {
    const { release, mutationLoading } = useReservations(tenantSlug);

    if (!reservation) return null;

    const handleRelease = async () => {
        try {
            await release(reservation.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!reservation}
            title="Release Reservation"
            description={`Are you sure you want to release the reservation for ${reservation.quantity} units? This will remove the hold on the inventory.`}
            confirmLabel="Release Reservation"
            isDestructive={false}
            isLoading={mutationLoading}
            onConfirm={handleRelease}
            onCancel={onClose}
        />
    );
};

export default ReservationReleaseDialog;
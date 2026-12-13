import { type FC } from "react";
import { useReservations } from "@/hooks/inventory";
import type { StockReservation } from "@/types/inventory";
import InventoryConfirmDialog from "../common/InventoryConfirmDialog";

interface ReservationExpireDialogProps {
    tenantSlug: string;
    reservation: StockReservation | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReservationExpireDialog: FC<ReservationExpireDialogProps> = ({ tenantSlug, reservation, onClose, onSuccess }) => {
    const { expire, mutationLoading } = useReservations(tenantSlug);

    if (!reservation) return null;

    const handleExpire = async () => {
        try {
            await expire(reservation.id);
            onSuccess();
            onClose();
        } catch {
            // Error handled by store
        }
    };

    return (
        <InventoryConfirmDialog
            isOpen={!!reservation}
            title="Force Expire Reservation"
            description={`Are you sure you want to force-expire this reservation? This action will release the held inventory immediately.`}
            confirmLabel="Expire Reservation"
            isDestructive={true}
            isLoading={mutationLoading}
            onConfirm={handleExpire}
            onCancel={onClose}
        />
    );
};

export default ReservationExpireDialog;
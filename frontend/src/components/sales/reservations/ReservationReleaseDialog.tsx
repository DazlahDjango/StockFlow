// frontend/src/components/sales/reservations/ReservationReleaseDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReservations } from "@/hooks/sales";

interface ReservationReleaseDialogProps {
    tenantSlug: string;
    reservationId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReservationReleaseDialog = ({ tenantSlug, reservationId, isOpen, onClose, onSuccess }: ReservationReleaseDialogProps) => {
    const { release } = useReservations(tenantSlug);
    const [reason, setReason] = useState("manual_release");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await release(reservationId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={handleSubmit}
            title="Release Reservation"
            description={
                <div className="sls-mt-4">
                    <p className="sls-mb-4">Releasing this reservation will return the stock to the available pool.</p>
                    <SalesFormField label="Reason">
                        <input type="text" className="sls-input" value={reason} onChange={(e) => setReason(e.target.value)} />
                    </SalesFormField>
                </div>
            }
            confirmLabel="Release"
            variant="danger"
            isLoading={isLoading}
        />
    );
};

export default ReservationReleaseDialog;
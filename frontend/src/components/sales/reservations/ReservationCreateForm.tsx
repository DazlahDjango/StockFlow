// frontend/src/components/sales/reservations/ReservationCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useReservations } from "@/hooks/sales";
import type { ReservationCreatePayload } from "@/types/sales";

interface ReservationCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ReservationCreateForm = ({ tenantSlug, onSuccess, onCancel }: ReservationCreateFormProps) => {
    const { create } = useReservations(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [formData, setFormData] = useState<ReservationCreatePayload>({ order_id: "", line_id: "", quantity: "" });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        try {
            await create(formData);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            <SalesFormField label="Order ID" required>
                <input type="text" className="sls-input" required value={formData.order_id} onChange={(e) => setFormData({ ...formData, order_id: e.target.value })} />
            </SalesFormField>
            <SalesFormField label="Line ID (Optional)">
                <input type="text" className="sls-input" value={formData.line_id ?? ""} onChange={(e) => setFormData({ ...formData, line_id: e.target.value })} />
            </SalesFormField>
            <SalesFormField label="Quantity (Optional, reserves max available if empty)">
                <input type="number" className="sls-input" step="0.001" value={formData.quantity} onChange={(e) => setFormData({ ...formData, quantity: e.target.value })} />
            </SalesFormField>

            <SalesFormActions submitLabel="Create Reservation" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={formData.order_id.length > 0} />
        </form>
    );
};

export default ReservationCreateForm;
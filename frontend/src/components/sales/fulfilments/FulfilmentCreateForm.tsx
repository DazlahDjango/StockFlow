// frontend/src/components/sales/fulfilments/FulfilmentCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useFulfilments } from "@/hooks/sales";
import type { FulfilmentCreatePayload } from "@/types/sales";

interface FulfilmentCreateFormProps {
    tenantSlug: string;
    orderId: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const FulfilmentCreateForm = ({ tenantSlug, orderId, onSuccess, onCancel }: FulfilmentCreateFormProps) => {
    const { create } = useFulfilments(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [formData, setFormData] = useState<FulfilmentCreatePayload>({ order_id: orderId, warehouse_id: "" });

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
            <SalesFormField label="Warehouse ID (Optional)">
                <input type="text" className="sls-input" value={formData.warehouse_id || ""} onChange={(e) => setFormData({ ...formData, warehouse_id: e.target.value })} />
            </SalesFormField>
            <SalesFormActions submitLabel="Create Fulfilment" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={true} />
        </form>
    );
};

export default FulfilmentCreateForm;
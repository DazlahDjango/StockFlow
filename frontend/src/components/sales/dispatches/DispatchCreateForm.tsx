// frontend/src/components/sales/dispatches/DispatchCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useDispatches } from "@/hooks/sales";
import type { DispatchCreatePayload } from "@/types/sales";

interface DispatchCreateFormProps {
    tenantSlug: string;
    fulfilmentId: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const DispatchCreateForm = ({ tenantSlug, fulfilmentId, onSuccess, onCancel }: DispatchCreateFormProps) => {
    const { create } = useDispatches(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [formData, setFormData] = useState<DispatchCreatePayload>({ fulfilment_id: fulfilmentId, carrier: "", tracking_number: "" });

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
            <SalesFormField label="Carrier">
                <input type="text" className="sls-input" value={formData.carrier} onChange={(e) => setFormData({ ...formData, carrier: e.target.value })} />
            </SalesFormField>
            <SalesFormField label="Tracking Number">
                <input type="text" className="sls-input" value={formData.tracking_number} onChange={(e) => setFormData({ ...formData, tracking_number: e.target.value })} />
            </SalesFormField>
            <SalesFormActions submitLabel="Create Dispatch" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={true} />
        </form>
    );
};

export default DispatchCreateForm;
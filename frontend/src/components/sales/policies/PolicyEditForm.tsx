// frontend/src/components/sales/policies/PolicyEditForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { PolicyValueEditor } from "./PolicyValueEditor";
import { useSalesPolicies } from "@/hooks/sales";
import type { SalesPolicy, SalesPolicyUpdatePayload } from "@/types/sales";

interface PolicyEditFormProps {
    tenantSlug: string;
    policy: SalesPolicy;
    onSuccess: () => void;
    onCancel: () => void;
}

export const PolicyEditForm = ({ tenantSlug, policy, onSuccess, onCancel }: PolicyEditFormProps) => {
    const { update } = useSalesPolicies(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDirty, setIsDirty] = useState(false);
    const [formData, setFormData] = useState<SalesPolicyUpdatePayload>({
        key: policy.key,
        value: policy.value,
        is_enabled: policy.is_enabled,
        is_required: policy.is_required,
        is_overridable: policy.is_overridable,
        description: policy.description,
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        try {
            await update(policy.id, formData);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            <SalesFormField label="Description">
                <textarea className="sls-textarea" rows={2} value={formData.description} onChange={(e) => { setFormData({ ...formData, description: e.target.value }); setIsDirty(true); }} />
            </SalesFormField>

            <div className="sls-form-row">
                <SalesFormField label="Enabled">
                    <select className="sls-select" value={String(formData.is_enabled)} onChange={(e) => { setFormData({ ...formData, is_enabled: e.target.value === "true" }); setIsDirty(true); }}>
                        <option value="true">Yes</option>
                        <option value="false">No</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Required">
                    <select className="sls-select" value={String(formData.is_required)} onChange={(e) => { setFormData({ ...formData, is_required: e.target.value === "true" }); setIsDirty(true); }}>
                        <option value="true">Yes</option>
                        <option value="false">No</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Overridable">
                    <select className="sls-select" value={String(formData.is_overridable)} onChange={(e) => { setFormData({ ...formData, is_overridable: e.target.value === "true" }); setIsDirty(true); }}>
                        <option value="true">Yes</option>
                        <option value="false">No</option>
                    </select>
                </SalesFormField>
            </div>

            <div className="sls-mt-4">
                <h4 className="sls-panel-title">Policy Value</h4>
                <PolicyValueEditor value={formData.value} onChange={(val) => { setFormData({ ...formData, value: val }); setIsDirty(true); }} />
            </div>

            <SalesFormActions submitLabel="Save Policy" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={isDirty} />
        </form>
    );
};

export default PolicyEditForm;
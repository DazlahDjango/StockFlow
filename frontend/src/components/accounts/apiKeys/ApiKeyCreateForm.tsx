import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader } from "react-icons/lu";
import type { APIKeyCreatePayload, APIKeyScope } from "@/types/accounts";

interface ApiKeyCreateFormProps {
    onSubmit: (data: APIKeyCreatePayload) => Promise<void>;
    isLoading?: boolean;
    onCancel: () => void;
}

const AVAILABLE_SCOPES: { label: string; value: APIKeyScope; description: string }[] = [
    { label: "Read", value: "read", description: "Read-only access to data." },
    { label: "Write", value: "write", description: "Modify data (create, update, delete)." },
    { label: "Admin", value: "admin", description: "Full access including configuration." },
];

const ApiKeyCreateForm: React.FC<ApiKeyCreateFormProps> = ({ onSubmit, isLoading, onCancel }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<APIKeyCreatePayload>({
        defaultValues: { scopes: ["read"] }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-form-group">
                <label>Key Name</label>
                <input
                    type="text"
                    {...register("name", { required: "Name is required" })}
                    className="acc-input"
                    placeholder="e.g. Zapier Integration"
                />
                {errors.name && <span className="acc-error-text">{errors.name.message}</span>}
            </div>

            <div className="acc-form-group">
                <label>Scopes</label>
                <div className="acc-checkbox-group">
                    {AVAILABLE_SCOPES.map(scope => (
                        <label key={scope.value} className="acc-checkbox-label acc-checkbox-card">
                            <input
                                type="checkbox"
                                value={scope.value}
                                {...register("scopes")}
                                className="acc-checkbox"
                            />
                            <div>
                                <span className="font-medium text-[var(--sf-text)]">{scope.label}</span>
                                <p className="acc-text-muted text-xs m-0">{scope.description}</p>
                            </div>
                        </label>
                    ))}
                </div>
            </div>

            <div className="acc-form-actions">
                <button type="button" className="acc-btn-secondary" onClick={onCancel} disabled={isLoading}>
                    Cancel
                </button>
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Generating...</> : "Generate Key"}
                </button>
            </div>
        </form>
    );
};

export default ApiKeyCreateForm;
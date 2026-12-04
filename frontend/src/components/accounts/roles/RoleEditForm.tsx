import React from "react";
import { useForm, Controller } from "react-hook-form";
import { LuLoader } from "react-icons/lu";
import type { Role, RoleCreatePayload, Permission } from "@/types/accounts";
import RolePermissionsPicker from "./RolePermissionsPicker";

interface RoleEditFormProps {
    role?: Role; // If provided, we are editing. If undefined, we are creating.
    permissions: Permission[];
    onSubmit: (data: RoleCreatePayload) => Promise<void>;
    isLoading?: boolean;
    onCancel: () => void;
}

const RoleEditForm: React.FC<RoleEditFormProps> = ({ role, permissions, onSubmit, isLoading, onCancel }) => {
    const { register, handleSubmit, control, formState: { errors } } = useForm<RoleCreatePayload>({
        defaultValues: {
            name: role?.name || "",
            code: role?.code || "",
            description: role?.description || "",
            is_default: role?.is_default || false,
            permission_codes: role?.permissions.map(p => p.code) || [],
        }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-form-row">
                <div className="acc-form-group">
                    <label>Role Name</label>
                    <input type="text" {...register("name", { required: "Name is required" })} className="acc-input" />
                    {errors.name && <span className="acc-error-text">{errors.name.message}</span>}
                </div>
                <div className="acc-form-group">
                    <label>Role Code (e.g. warehouse_manager)</label>
                    <input
                        type="text"
                        {...register("code", { required: "Code is required", pattern: { value: /^[a-z0-9_]+$/, message: "Lowercase letters, numbers, and underscores only" } })}
                        className="acc-input"
                        disabled={!!role} // Code cannot be changed on edit
                    />
                    {errors.code && <span className="acc-error-text">{errors.code.message}</span>}
                </div>
            </div>

            <div className="acc-form-group">
                <label>Description</label>
                <textarea {...register("description")} className="acc-input" rows={2} />
            </div>

            <div className="acc-form-group">
                <label className="acc-checkbox-label">
                    <input type="checkbox" {...register("is_default")} className="acc-checkbox" />
                    <span>Set as default role for new users</span>
                </label>
            </div>

            <div className="acc-form-group">
                <label className="acc-mb-4 block font-medium">Permissions</label>
                <Controller
                    control={control}
                    name="permission_codes"
                    render={({ field }) => (
                        <RolePermissionsPicker
                            permissions={permissions}
                            selectedCodes={field.value || []}
                            onChange={field.onChange}
                        />
                    )}
                />
            </div>

            <div className="acc-form-actions">
                <button type="button" className="acc-btn-secondary" onClick={onCancel} disabled={isLoading}>
                    Cancel
                </button>
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Saving...</> : role ? "Save Changes" : "Create Role"}
                </button>
            </div>
        </form>
    );
};

export default RoleEditForm;
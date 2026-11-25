import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader } from "react-icons/lu";
import type { UserCreatePayload } from "@/types/accounts";

interface UserCreateFormProps {
    onSubmit: (data: UserCreatePayload) => Promise<void>;
    isLoading?: boolean;
    onCancel: () => void;
}

const UserCreateForm: React.FC<UserCreateFormProps> = ({ onSubmit, isLoading, onCancel }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<UserCreatePayload>();

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-form-row">
                <div className="acc-form-group">
                    <label>First Name</label>
                    <input type="text" {...register("first_name", { required: "Required" })} className="acc-input" />
                </div>
                <div className="acc-form-group">
                    <label>Last Name</label>
                    <input type="text" {...register("last_name", { required: "Required" })} className="acc-input" />
                </div>
            </div>

            <div className="acc-form-group">
                <label>Email</label>
                <input type="email" {...register("email", { required: "Required" })} className="acc-input" />
            </div>

            <div className="acc-form-group">
                <label>Username</label>
                <input type="text" {...register("username", { required: "Required" })} className="acc-input" />
            </div>

            <div className="acc-form-group">
                <label>Temporary Password</label>
                <input type="password" {...register("password", { required: "Required", minLength: 12 })} className="acc-input" />
            </div>

            <div className="acc-form-actions">
                <button type="button" className="acc-btn-secondary" onClick={onCancel} disabled={isLoading}>
                    Cancel
                </button>
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Creating...</> : "Create User"}
                </button>
            </div>
        </form>
    );
};

export default UserCreateForm;
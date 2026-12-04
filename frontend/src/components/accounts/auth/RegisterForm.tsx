import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router-dom";
import { LuEye, LuEyeOff, LuLoader } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { UserCreatePayload } from "@/types/accounts";

interface RegisterFormProps {
    onSubmit: (data: UserCreatePayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
    tenantSlug: string;
}

export const RegisterForm: React.FC<RegisterFormProps> = ({ onSubmit, isLoading, serverError, tenantSlug }) => {
    const [showPassword, setShowPassword] = useState(false);
    const { register, handleSubmit, formState: { errors } } = useForm<UserCreatePayload>();

    return (
        <LoginLayout title="Create an account" subtitle="Join your team on StockFlow">
            <form onSubmit={handleSubmit(onSubmit)} className="acc-auth-form">
                {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

                <div className="acc-form-row">
                    <div className="acc-form-group">
                        <label>First name</label>
                        <input type="text" {...register("first_name", { required: "Required" })} className="acc-input" />
                        {errors.first_name && <span className="acc-error-text">{errors.first_name.message}</span>}
                    </div>
                    <div className="acc-form-group">
                        <label>Last name</label>
                        <input type="text" {...register("last_name", { required: "Required" })} className="acc-input" />
                        {errors.last_name && <span className="acc-error-text">{errors.last_name.message}</span>}
                    </div>
                </div>

                <div className="acc-form-group">
                    <label>Email address</label>
                    <input type="email" {...register("email", { required: "Email is required" })} className="acc-input" />
                    {errors.email && <span className="acc-error-text">{errors.email.message}</span>}
                </div>

                <div className="acc-form-group">
                    <label>Username</label>
                    <input type="text" {...register("username", { required: "Username is required" })} className="acc-input" />
                    {errors.username && <span className="acc-error-text">{errors.username.message}</span>}
                </div>

                <div className="acc-form-group">
                    <label>Password</label>
                    <div className="acc-input-wrapper">
                        <input
                            type={showPassword ? "text" : "password"}
                            {...register("password", { required: "Password is required", minLength: { value: 12, message: "Must be at least 12 characters" } })}
                            className={`acc-input ${errors.password ? "acc-input-error" : ""}`}
                        />
                        <button type="button" className="acc-password-toggle" onClick={() => setShowPassword(!showPassword)}>
                            {showPassword ? <LuEyeOff size={18} /> : <LuEye size={18} />}
                        </button>
                    </div>
                    {errors.password && <span className="acc-error-text">{errors.password.message}</span>}
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-primary">
                    {isLoading ? <><LuLoader className="acc-spin" /> Creating account...</> : "Create account"}
                </button>

                <p className="acc-auth-footer-text">
                    Already have an account? <Link to={`/t/${tenantSlug}/accounts/login`} className="acc-link">Sign in</Link>
                </p>
            </form>
        </LoginLayout>
    );
};

export default RegisterForm;
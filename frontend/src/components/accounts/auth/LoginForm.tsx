import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router-dom";
import { LuEye, LuEyeOff, LuLoader } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { LoginPayload } from "@/types/accounts";

interface LoginFormProps {
    onSubmit: (data: LoginPayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
    tenantSlug?: string;
    platform?: boolean;
    tenantSlugEditable?: boolean;
    onTenantSlugChange?: (tenantSlug: string) => void;
}

export const LoginForm: React.FC<LoginFormProps> = ({
    onSubmit,
    isLoading,
    serverError,
    tenantSlug,
    platform = false,
    tenantSlugEditable = false,
    onTenantSlugChange,
}) => {
    const [showPassword, setShowPassword] = useState(false);
    const { register, handleSubmit, formState: { errors } } = useForm<LoginPayload>();

    return (
        <LoginLayout
            title={platform ? "Platform administration" : "Welcome back"}
            subtitle={platform ? "Sign in to the platform console" : "Sign in to your workspace"}
        >
            <form onSubmit={handleSubmit(onSubmit)} className="acc-auth-form">
                {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

                <div className="acc-form-group">
                    <label htmlFor="email">Email address</label>
                    <input
                        id="email"
                        type="email"
                        {...register("email", { required: "Email is required" })}
                        className={`acc-input ${errors.email ? "acc-input-error" : ""}`}
                        placeholder="you@company.com"
                        autoComplete="email"
                    />
                    {errors.email && <span className="acc-error-text">{errors.email.message}</span>}
                </div>

                {tenantSlugEditable && (
                    <div className="acc-form-group">
                        <label htmlFor="tenantSlug">Workspace slug</label>
                        <input
                            id="tenantSlug"
                            type="text"
                            value={tenantSlug ?? ""}
                            onChange={(event) => onTenantSlugChange?.(event.target.value)}
                            className="acc-input"
                            placeholder="kifaru-outdoor"
                            autoCapitalize="none"
                            autoCorrect="off"
                            spellCheck={false}
                            required
                        />
                    </div>
                )}

                <div className="acc-form-group">
                    <div className="acc-label-row">
                        <label htmlFor="password">Password</label>
                        {!platform && tenantSlug && (
                            <Link to={`/t/${tenantSlug}/accounts/forgot-password`} className="acc-link">
                                Forgot password?
                            </Link>
                        )}
                    </div>
                    <div className="acc-input-wrapper">
                        <input
                            id="password"
                            type={showPassword ? "text" : "password"}
                            {...register("password", { required: "Password is required" })}
                            className={`acc-input ${errors.password ? "acc-input-error" : ""}`}
                            placeholder="••••••••"
                            autoComplete="current-password"
                        />
                        <button
                            type="button"
                            className="acc-password-toggle"
                            onClick={() => setShowPassword(!showPassword)}
                            aria-label={showPassword ? "Hide password" : "Show password"}
                        >
                            {showPassword ? <LuEyeOff size={18} /> : <LuEye size={18} />}
                        </button>
                    </div>
                    {errors.password && <span className="acc-error-text">{errors.password.message}</span>}
                </div>

                <div className="acc-form-row">
                    <label className="acc-checkbox-label">
                        <input type="checkbox" className="acc-checkbox" />
                        <span>Remember me for 30 days</span>
                    </label>
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-primary">
                    {isLoading ? <><LuLoader className="acc-spin" /> Signing in...</> : "Sign in"}
                </button>

                <p className="acc-auth-footer-text">
                    {platform ? (
                        <Link to="/accounts/login" className="acc-link">Tenant sign in</Link>
                    ) : tenantSlug ? (
                        <>
                            Don't have an account?{" "}
                            <Link to={`/t/${tenantSlug}/accounts/register`} className="acc-link">
                                Create one
                            </Link>
                            <br />
                            <Link to="/platform/login" className="acc-link">Platform administrator sign in</Link>
                        </>
                    ) : null}
                </p>
            </form>
        </LoginLayout>
    );
};

export default LoginForm;
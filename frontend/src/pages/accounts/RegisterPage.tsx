import React from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useAuth } from "@/hooks/accounts";
import { RegisterForm } from "@/components/accounts/auth";
import { userService } from "@/services/accounts";
import { ApiError } from "@/services/accounts";
import { toast } from "sonner";
import type { UserCreatePayload } from "@/types/accounts";

const getErrorMessage = (err: unknown): string | null => {
    if (err instanceof ApiError) return err.message;
    if (err && typeof err === "object" && "message" in err) return String((err as { message: string }).message);
    return null;
};

const RegisterPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const navigate = useNavigate();
    const { submitting, error } = useAuth();

    const handleRegister = async (data: UserCreatePayload) => {
        try {
            // Directly call userService since registration is a public action
            await userService.createUser(tenantSlug, data);
            toast.success("Account created! Please check your email to verify.");
            navigate(`/accounts/verify-email?email=${data.email}`);
        } catch (err) {
            toast.error(getErrorMessage(err) || "Registration failed.");
        }
    };

    return (
        <RegisterForm
            onSubmit={handleRegister}
            isLoading={submitting}
            serverError={getErrorMessage(error)}
            tenantSlug={tenantSlug}
        />
    );
};

export default RegisterPage;
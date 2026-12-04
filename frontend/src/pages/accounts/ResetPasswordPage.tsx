import React, { useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { ResetPasswordForm } from "@/components/accounts/auth";
import { passwordService } from "@/services/accounts";
import { toast } from "sonner";

const ResetPasswordPage: React.FC = () => {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const token = searchParams.get("token") || "";

    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleReset = async (data: any) => {
        setIsLoading(true);
        setError(null);
        try {
            await passwordService.confirmReset(data);
            toast.success("Password reset successfully. Please log in.");
            navigate("/accounts/login");
        } catch (err: any) {
            setError(err.message || "Failed to reset password.");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <ResetPasswordForm
            onSubmit={handleReset}
            isLoading={isLoading}
            serverError={error}
            token={token}
        />
    );
};

export default ResetPasswordPage;
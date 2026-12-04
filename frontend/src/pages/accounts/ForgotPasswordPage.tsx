import React, { useState } from "react";
import { useParams } from "react-router-dom";
import { ForgotPasswordForm } from "@/components/accounts/auth";
import { passwordService } from "@/services/accounts";

const ForgotPasswordPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const [isLoading, setIsLoading] = useState(false);
    const [successMessage, setSuccessMessage] = useState<string | null>(null);

    const handleRequest = async (data: { email: string }) => {
        setIsLoading(true);
        try {
            await passwordService.requestReset(data);
            setSuccessMessage("If an account exists, a reset link has been sent.");
        } catch (err) {
            // Anti-enumeration: Always show success message
            setSuccessMessage("If an account exists, a reset link has been sent.");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <ForgotPasswordForm
            onSubmit={handleRequest}
            isLoading={isLoading}
            successMessage={successMessage}
            tenantSlug={tenantSlug}
        />
    );
};

export default ForgotPasswordPage;
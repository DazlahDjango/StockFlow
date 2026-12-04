import React, { useState } from "react";
import { useSearchParams, useParams, useNavigate } from "react-router-dom";
import { useInvitations } from "@/hooks/accounts";
import { toast } from "sonner";

const AcceptInvitationPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const { acceptInvitation, submitting } = useInvitations();

    const token = searchParams.get("token") || "";
    const [isSuccess, setIsSuccess] = useState(false);

    const handleAccept = async () => {
        if (!token) {
            toast.error("Invalid invitation link.");
            return;
        }
        try {
            await acceptInvitation(tenantSlug, { token, email: "" }); // Email usually auto-resolved from token
            setIsSuccess(true);
            toast.success("Invitation accepted!");
        } catch (err) {
            toast.error("Failed to accept invitation. It may be expired.");
        }
    };

    return (
        <div className="acc-auth-bg">
            <div className="acc-auth-card">
                {isSuccess ? (
                    <>
                        <h2 className="acc-auth-title">Welcome to the team!</h2>
                        <p className="acc-auth-subtitle">Your account has been linked to this workspace.</p>
                        <button className="acc-btn-primary mt-6" onClick={() => navigate(`/t/${tenantSlug}/dashboard`)}>
                            Go to Dashboard
                        </button>
                    </>
                ) : (
                    <>
                        <h2 className="acc-auth-title">Workspace Invitation</h2>
                        <p className="acc-auth-subtitle">You have been invited to join this StockFlow workspace.</p>
                        <button className="acc-btn-primary mt-6" onClick={handleAccept} disabled={submitting}>
                            {submitting ? "Accepting..." : "Accept Invitation"}
                        </button>
                    </>
                )}
            </div>
        </div>
    );
};

export default AcceptInvitationPage;
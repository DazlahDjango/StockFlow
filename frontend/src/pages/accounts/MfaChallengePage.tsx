import React, { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useMfa } from "@/hooks/accounts";
import { MfaChallengeForm, MfaEnrollForm } from "@/components/accounts/auth";
import { toast } from "sonner";

const MfaChallengePage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const navigate = useNavigate();
    const { enrollMfa, confirmMfa, submitting } = useMfa();

    const [step, setStep] = useState<"challenge" | "scan" | "backup">("challenge");
    const [enrollData, setEnrollData] = useState<any>(null);
    const [backupCodes, setBackupCodes] = useState<string[]>([]);

    const handleChallenge = async (data: any) => {
        try {
            const res = await enrollMfa(tenantSlug, { name: "Authenticator" });
            setEnrollData(res);
            setStep("scan");
        } catch (err) {
            toast.error("Failed to start MFA enrollment.");
        }
    };

    const handleConfirm = async (code: string) => {
        try {
            const res = await confirmMfa(tenantSlug, { device_id: enrollData.device_id, code });
            setBackupCodes(res.backup_codes);
            setStep("backup");
        } catch (err) {
            toast.error("Invalid code. Please try again.");
        }
    };

    if (step === "challenge") {
        return <MfaChallengeForm onConfirm={handleChallenge} isLoading={submitting} />;
    }

    if (step === "scan") {
        return (
            <MfaEnrollForm
                onConfirm={handleConfirm}
                isLoading={submitting}
                provisioningUri={enrollData.provisioning_uri}
                secret={enrollData.secret}
            />
        );
    }

    return (
        <div className="acc-p-8">
            <h2>MFA Enabled!</h2>
            <p>Save your backup codes:</p>
            <div className="acc-backup-grid">
                {backupCodes.map((c) => <code key={c}>{c}</code>)}
            </div>
            <button className="acc-btn-primary mt-4" onClick={() => navigate(`/t/${tenantSlug}/dashboard`)}>
                Done
            </button>
        </div>
    );
};

export default MfaChallengePage;
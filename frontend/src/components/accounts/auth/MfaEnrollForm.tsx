import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader, LuCopy, LuCheck } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";

interface MfaEnrollFormProps {
    onConfirm: (code: string) => Promise<void>;
    isLoading?: boolean;
    provisioningUri: string;
    secret: string;
    backupCodes?: string[];
}

export const MfaEnrollForm: React.FC<MfaEnrollFormProps> = ({ onConfirm, isLoading, provisioningUri, secret, backupCodes }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<{ code: string }>();
    const [copied, setCopied] = React.useState(false);

    const handleCopy = () => {
        navigator.clipboard.writeText(secret);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    if (backupCodes) {
        return (
            <LoginLayout title="Save your backup codes" subtitle="Store these somewhere safe">
                <div className="acc-auth-form">
                    <div className="acc-backup-codes-grid">
                        {backupCodes.map(code => <code key={code}>{code}</code>)}
                    </div>
                    <p className="acc-auth-muted-text acc-text-center">You will not be able to see these again.</p>
                </div>
            </LoginLayout>
        );
    }

    return (
        <LoginLayout title="Scan the QR code" subtitle="Scan this with your authenticator app">
            <form onSubmit={handleSubmit((data) => onConfirm(data.code))} className="acc-auth-form">
                <div className="acc-qr-wrapper">
                    <img src={provisioningUri} alt="MFA QR Code" className="acc-qr-image" />
                </div>

                <div className="acc-auth-secret-box">
                    <span>Secret Key</span>
                    <code>{secret}</code>
                    <button type="button" onClick={handleCopy} className="acc-copy-btn">
                        {copied ? <LuCheck size={16} /> : <LuCopy size={16} />}
                    </button>
                </div>

                <div className="acc-form-group">
                    <label>Verification Code</label>
                    <input
                        type="text"
                        maxLength={6}
                        {...register("code", { required: "Code is required" })}
                        className={`acc-input acc-input-code ${errors.code ? "acc-input-error" : ""}`}
                        placeholder="000000"
                    />
                    {errors.code && <span className="acc-error-text">{errors.code.message}</span>}
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-primary">
                    {isLoading ? <><LuLoader className="acc-spin" /> Verifying...</> : "Verify and enable"}
                </button>
            </form>
        </LoginLayout>
    );
};

export default MfaEnrollForm;
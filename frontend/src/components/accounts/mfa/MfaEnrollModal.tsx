import React, { useState } from "react";
import { LuX, LuLoader, LuCopy, LuCheck } from "react-icons/lu";
import type { MFAEnrollStartResponse } from "@/types/accounts";

interface MfaEnrollModalProps {
    isOpen: boolean;
    step: "scan" | "verify" | "backup";
    enrollData: MFAEnrollStartResponse | null;
    backupCodes: string[];
    onConfirm: (code: string) => Promise<void>;
    onClose: () => void;
    isLoading?: boolean;
}

const MfaEnrollModal: React.FC<MfaEnrollModalProps> = ({
    isOpen, step, enrollData, backupCodes, onConfirm, onClose, isLoading
}) => {
    const [code, setCode] = useState("");
    const [copied, setCopied] = useState(false);

    if (!isOpen) return null;

    const handleCopySecret = () => {
        if (enrollData?.secret) {
            navigator.clipboard.writeText(enrollData.secret);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        }
    };

    return (
        <div className="acc-modal-overlay">
            <div className="acc-modal-content acc-mfa-modal">
                <div className="acc-modal-header">
                    <h3>Enable Two-Factor Authentication</h3>
                    <button className="acc-icon-btn" onClick={onClose} aria-label="Close">
                        <LuX size={20} />
                    </button>
                </div>

                {step === "scan" && enrollData && (
                    <div className="acc-mfa-step">
                        <p className="acc-text-secondary">Scan this QR code with your authenticator app (Google Authenticator, Authy, etc.).</p>

                        <div className="acc-qr-wrapper">
                            <img src={enrollData.provisioning_uri} alt="MFA QR Code" className="acc-qr-image" />
                        </div>

                        <div className="acc-auth-secret-box">
                            <span>Secret Key</span>
                            <code>{enrollData.secret}</code>
                            <button type="button" onClick={handleCopySecret} className="acc-copy-btn">
                                {copied ? <LuCheck size={16} /> : <LuCopy size={16} />}
                            </button>
                        </div>

                        <div className="acc-form-actions">
                            <button className="acc-btn-secondary" onClick={onClose}>Cancel</button>
                            <button className="acc-btn-primary" onClick={() => {
                                // Parent should handle step transition by re-rendering this modal with step="verify"
                                // For simplicity, we can just let the parent handle the button click if we passed an onNext prop
                            }}>Next Step</button>
                        </div>
                    </div>
                )}

                {step === "verify" && (
                    <div className="acc-mfa-step">
                        <p className="acc-text-secondary">Enter the 6-digit code from your authenticator app to verify setup.</p>
                        <div className="acc-form-group acc-mt-4">
                            <input
                                type="text"
                                inputMode="numeric"
                                maxLength={6}
                                className="acc-input acc-input-code"
                                placeholder="000000"
                                value={code}
                                onChange={(e) => setCode(e.target.value)}
                            />
                        </div>
                        <div className="acc-form-actions">
                            <button className="acc-btn-secondary" onClick={onClose}>Cancel</button>
                            <button className="acc-btn-primary" onClick={() => onConfirm(code)} disabled={isLoading || code.length < 6}>
                                {isLoading ? <><LuLoader className="acc-spin" /> Verifying...</> : "Verify & Enable"}
                            </button>
                        </div>
                    </div>
                )}

                {step === "backup" && (
                    <div className="acc-mfa-step">
                        <p className="acc-text-warning">Save these backup codes. You will not see them again.</p>
                        <div className="acc-backup-grid">
                            {backupCodes.map((bc, i) => (
                                <code key={i} className="acc-backup-code">{bc}</code>
                            ))}
                        </div>
                        <div className="acc-form-actions">
                            <button className="acc-btn-primary w-full" onClick={onClose}>I've saved my codes</button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default MfaEnrollModal;
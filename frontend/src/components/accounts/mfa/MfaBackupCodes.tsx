import React from "react";
import { LuDownload, LuCopy, LuCircleAlert } from "react-icons/lu";

interface MfaBackupCodesProps {
    codes: string[];
    onClose: () => void;
}

const MfaBackupCodes: React.FC<MfaBackupCodesProps> = ({ codes, onClose }) => {
    const handleCopy = () => {
        navigator.clipboard.writeText(codes.join("\n"));
    };

    const handleDownload = () => {
        const blob = new Blob([`StockFlow MFA Backup Codes\n\n${codes.join("\n")}`], { type: "text/plain" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "stockflow-backup-codes.txt";
        a.click();
        URL.revokeObjectURL(url);
    };

    return (
        <div className="acc-backup-codes-container">
            <div className="acc-backup-warning">
                <LuCircleAlert size={20} className="acc-text-warning" />
                <p>These codes will not be shown again. Store them somewhere safe.</p>
            </div>

            <div className="acc-backup-grid">
                {codes.map((code, index) => (
                    <code key={index} className="acc-backup-code">{code}</code>
                ))}
            </div>

            <div className="acc-backup-actions">
                <button className="acc-btn-secondary" onClick={handleCopy}>
                    <LuCopy size={16} /> Copy all
                </button>
                <button className="acc-btn-secondary" onClick={handleDownload}>
                    <LuDownload size={16} /> Download
                </button>
                <button className="acc-btn-primary" onClick={onClose}>
                    I've saved them
                </button>
            </div>
        </div>
    );
};

export default MfaBackupCodes;
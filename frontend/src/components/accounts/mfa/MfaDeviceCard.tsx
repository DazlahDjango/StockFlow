import React from "react";
import { LuShieldCheck, LuShieldAlert, LuKey, LuSmartphone, LuMail, LuTrash2 } from "react-icons/lu";
import type { MFADevice } from "@/types/accounts";
import { LastSeenText } from "../common/LastSeenText";

interface MfaDeviceCardProps {
    device: MFADevice;
    onRemoveClick?: (device: MFADevice) => void;
    isRemoving?: boolean;
}

const MfaDeviceCard: React.FC<MfaDeviceCardProps> = ({ device, onRemoveClick, isRemoving }) => {
    const getIcon = () => {
        switch (device.mfa_type) {
            case "totp": return <LuSmartphone size={24} />;
            case "email": return <LuMail size={24} />;
            case "backup_codes": return <LuKey size={24} />;
            default: return <LuShieldCheck size={24} />;
        }
    };

    return (
        <div className={`acc-mfa-card ${device.is_primary ? "acc-mfa-card-primary" : ""}`}>
            <div className="acc-mfa-card-header">
                <div className={`acc-mfa-icon ${device.is_confirmed ? "acc-text-success" : "acc-text-warning"}`}>
                    {getIcon()}
                </div>
                <div className="acc-mfa-title">
                    <h4>{device.name || device.mfa_type.toUpperCase()}</h4>
                    {device.is_primary && <span className="acc-badge acc-badge-primary">Primary</span>}
                </div>
            </div>

            <div className="acc-mfa-details">
                <div className="acc-mfa-detail-item">
                    {device.is_confirmed ? (
                        <><LuShieldCheck size={16} className="acc-text-success" /><span>Confirmed</span></>
                    ) : (
                        <><LuShieldAlert size={16} className="acc-text-warning" /><span>Unconfirmed</span></>
                    )}
                </div>
                {device.last_used_at && (
                    <div className="acc-mfa-detail-item">
                        <span className="acc-text-muted">Last used:</span>
                        <LastSeenText dateString={device.last_used_at} />
                    </div>
                )}
            </div>

            {onRemoveClick && (
                <div className="acc-mfa-card-actions">
                    <button
                        className="acc-btn-danger acc-btn-sm w-full"
                        onClick={() => onRemoveClick(device)}
                        disabled={isRemoving}
                    >
                        <LuTrash2 size={16} /> Remove Device
                    </button>
                </div>
            )}
        </div>
    );
};

export default MfaDeviceCard;
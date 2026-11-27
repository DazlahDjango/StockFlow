import React from "react";
import { LuKey, LuClock, LuTrash2, LuShieldAlert } from "react-icons/lu";
import type { APIKey } from "@/types/accounts";
import { LastSeenText } from "../common/LastSeenText";
import { StatusBadge } from "../common/StatusBadge";

interface ApiKeyCardProps {
    apiKey: APIKey;
    onRevokeClick?: (key: APIKey) => void;
    isRevoking?: boolean;
}

const ApiKeyCard: React.FC<ApiKeyCardProps> = ({ apiKey, onRevokeClick, isRevoking }) => {
    return (
        <div className={`acc-apikey-card ${apiKey.status === "revoked" ? "acc-apikey-card-revoked" : ""}`}>
            <div className="acc-apikey-card-header">
                <div className="acc-apikey-icon">
                    <LuKey size={24} />
                </div>
                <div className="acc-apikey-title">
                    <h4>{apiKey.name}</h4>
                    <span className="acc-text-muted font-mono">{apiKey.prefix}••••••••</span>
                </div>
                <StatusBadge status={apiKey.status} />
            </div>

            <div className="acc-apikey-details">
                <div className="acc-apikey-detail-item">
                    <span className="acc-text-muted">Scopes:</span>
                    <div className="acc-apikey-scopes">
                        {apiKey.scopes.map(scope => (
                            <span key={scope} className="acc-badge acc-badge-neutral text-xs">{scope}</span>
                        ))}
                    </div>
                </div>
                <div className="acc-apikey-detail-item">
                    <LuClock size={16} className="acc-text-muted" />
                    <span>Created: {new Date(apiKey.created_at).toLocaleDateString()}</span>
                </div>
                <div className="acc-apikey-detail-item">
                    <LuClock size={16} className="acc-text-muted" />
                    <span>Last used: <LastSeenText dateString={apiKey.last_used_at} /></span>
                </div>
            </div>

            {apiKey.status === "active" && onRevokeClick && (
                <div className="acc-apikey-card-actions">
                    <button
                        className="acc-btn-danger acc-btn-sm w-full"
                        onClick={() => onRevokeClick(apiKey)}
                        disabled={isRevoking}
                    >
                        <LuShieldAlert size={16} /> Revoke Key
                    </button>
                </div>
            )}
        </div>
    );
};

export default ApiKeyCard;
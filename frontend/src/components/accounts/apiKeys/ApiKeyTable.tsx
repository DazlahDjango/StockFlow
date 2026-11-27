import React from "react";
import { LuKey, LuTrash2 } from "react-icons/lu";
import type { APIKey } from "@/types/accounts";
import { LastSeenText } from "../common/LastSeenText";
import { StatusBadge } from "../common/StatusBadge";

interface ApiKeyTableProps {
    apiKeys: APIKey[];
    onRevokeClick: (key: APIKey) => void;
    isRevoking?: boolean;
}

const ApiKeyTable: React.FC<ApiKeyTableProps> = ({ apiKeys, onRevokeClick, isRevoking }) => {
    return (
        <div className="acc-table-container">
            <table className="acc-table">
                <thead>
                    <tr>
                        <th>Name / Prefix</th>
                        <th>Status</th>
                        <th>Scopes</th>
                        <th>Last Used</th>
                        <th>Expires</th>
                        <th className="acc-th-actions"></th>
                    </tr>
                </thead>
                <tbody>
                    {apiKeys.map((key) => (
                        <tr key={key.id} className={`acc-tr ${key.status === "revoked" ? "acc-tr-muted" : ""}`}>
                            <td>
                                <div className="acc-table-user-cell">
                                    <div className="acc-text-muted">
                                        <LuKey size={16} />
                                    </div>
                                    <div className="acc-table-user-info">
                                        <span className="acc-table-user-name">{key.name}</span>
                                        <span className="acc-table-user-email font-mono">{key.prefix}••••••••</span>
                                    </div>
                                </div>
                            </td>
                            <td>
                                <StatusBadge status={key.status} />
                            </td>
                            <td>
                                <div className="acc-flex-row gap-1">
                                    {key.scopes.map(s => (
                                        <span key={s} className="acc-badge acc-badge-neutral text-xs">{s}</span>
                                    ))}
                                </div>
                            </td>
                            <td>
                                <LastSeenText dateString={key.last_used_at} fallback="Never" />
                            </td>
                            <td>
                                {key.expires_at ? new Date(key.expires_at).toLocaleDateString() : "Never"}
                            </td>
                            <td className="acc-td-actions">
                                {key.status === "active" && (
                                    <button
                                        className="acc-icon-btn acc-text-danger"
                                        onClick={() => onRevokeClick(key)}
                                        disabled={isRevoking}
                                        aria-label="Revoke API key"
                                        title="Revoke Key"
                                    >
                                        <LuTrash2 size={18} />
                                    </button>
                                )}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ApiKeyTable;
import React from "react";
import { LuKey } from "react-icons/lu";
import type { APIKey } from "@/types/accounts";
import { EmptyState } from "../common/EmptyState";
import ApiKeyCard from "./ApiKeyCard";
import ApiKeyTable from "./ApiKeyTable";

interface ApiKeyListProps {
    apiKeys: APIKey[];
    loading: boolean;
    viewMode?: "table" | "cards";
    onRevokeClick: (key: APIKey) => void;
    isRevoking?: boolean;
    onCreateClick: () => void;
}

const ApiKeyList: React.FC<ApiKeyListProps> = ({
    apiKeys,
    loading,
    viewMode = "table",
    onRevokeClick,
    isRevoking,
    onCreateClick,
}) => {
    if (loading && apiKeys.length === 0) {
        return (
            <div className="acc-flex-center acc-p-8">
                <div className="acc-spinner" />
                <span className="acc-ml-2 acc-text-secondary">Loading API keys...</span>
            </div>
        );
    }

    if (apiKeys.length === 0) {
        return (
            <EmptyState
                icon={<LuKey size={48} />}
                title="No API Keys"
                description="You haven't generated any API keys yet. Create one to integrate external services."
                action={
                    <button className="acc-btn-primary" onClick={onCreateClick}>
                        Create API Key
                    </button>
                }
            />
        );
    }

    return viewMode === "table" ? (
        <ApiKeyTable apiKeys={apiKeys} onRevokeClick={onRevokeClick} isRevoking={isRevoking} />
    ) : (
        <div className="acc-apikeys-grid">
            {apiKeys.map((key) => (
                <ApiKeyCard key={key.id} apiKey={key} onRevokeClick={onRevokeClick} isRevoking={isRevoking} />
            ))}
        </div>
    );
};

export default ApiKeyList;
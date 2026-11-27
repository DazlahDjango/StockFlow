import React from "react";
import { LuMonitor } from "react-icons/lu";
import type { Session } from "@/types/accounts";
import { EmptyState } from "../common/EmptyState";
import SessionCard from "./SessionCard";
import SessionTable from "./SessionTable";
import SessionFilters from "./SessionFilters";
import type { SessionStatus } from "@/types/accounts";

interface SessionListProps {
    sessions: Session[];
    loading: boolean;
    viewMode?: "table" | "cards";
    showUserColumn?: boolean;
    onRevokeClick: (session: Session) => void;
    isRevoking?: boolean;
    // Filters
    search: string;
    onSearchChange: (val: string) => void;
    statusFilter: SessionStatus | "";
    onStatusFilterChange: (val: SessionStatus | "") => void;
    onClearFilters: () => void;
}

const SessionList: React.FC<SessionListProps> = ({
    sessions,
    loading,
    viewMode = "table",
    showUserColumn = true,
    onRevokeClick,
    isRevoking,
    search,
    onSearchChange,
    statusFilter,
    onStatusFilterChange,
    onClearFilters,
}) => {
    const hasActiveFilters = search !== "" || statusFilter !== "";

    if (loading && sessions.length === 0) {
        return (
            <div className="acc-flex-center acc-p-8">
                <div className="acc-spinner" />
                <span className="acc-ml-2 acc-text-secondary">Loading sessions...</span>
            </div>
        );
    }

    return (
        <div className="acc-module-layout">
            <SessionFilters
                search={search}
                onSearchChange={onSearchChange}
                statusFilter={statusFilter}
                onStatusFilterChange={onStatusFilterChange}
                hasActiveFilters={hasActiveFilters}
                onClearFilters={onClearFilters}
            />

            {sessions.length === 0 ? (
                <EmptyState
                    icon={<LuMonitor size={48} />}
                    title={hasActiveFilters ? "No sessions found" : "No active sessions"}
                    description={
                        hasActiveFilters
                            ? "Try adjusting your filters."
                            : "There are no active sessions for this user."
                    }
                />
            ) : viewMode === "table" ? (
                <SessionTable
                    sessions={sessions}
                    onRevokeClick={onRevokeClick}
                    showUserColumn={showUserColumn}
                    isRevoking={isRevoking}
                />
            ) : (
                <div className="acc-sessions-grid">
                    {sessions.map((session) => (
                        <SessionCard
                            key={session.id}
                            session={session}
                            onRevokeClick={onRevokeClick}
                            isRevoking={isRevoking}
                        />
                    ))}
                </div>
            )}
        </div>
    );
};

export default SessionList;
import { User, Shield, MoreVertical } from "lucide-react";
import type { Assignment } from "@/types/warehouse";
import AssignmentRoleBadge from "../common/AssignmentRoleBadge";
import { formatDistanceToNow } from "date-fns";

interface AssignmentCardProps {
    assignment: Assignment;
    onEditRole: (a: Assignment) => void;
    onStatus: (a: Assignment) => void;
    onRevoke: (a: Assignment) => void;
}

export const AssignmentCard = ({ assignment, onEditRole, onStatus, onRevoke }: AssignmentCardProps) => {
    const isActive = assignment.status === "active";

    return (
        <div className="war-card">
            <div className="war-card-header">
                <div className="war-card-icon-wrap">
                    <User size={20} className="war-text-primary" />
                </div>
                <div className="war-card-title-group">
                    <span className="war-card-title">{assignment.user_name || "Unknown User"}</span>
                    <span className="war-card-subtitle">{assignment.user_email}</span>
                </div>
                <div className="war-card-actions">
                    <button className="war-icon-btn" onClick={() => onEditRole(assignment)}><Shield size={16} /></button>
                    <button className="war-icon-btn" onClick={() => onStatus(assignment)}><MoreVertical size={16} /></button>
                </div>
            </div>
            <div className="war-card-body">
                <div className="war-card-row">
                    <span className="war-text-muted text-sm">Role:</span>
                    <AssignmentRoleBadge role={assignment.role} />
                </div>
                <div className="war-card-row">
                    <span className="war-text-muted text-sm">Assigned:</span>
                    <span className="war-text-secondary">{assignment.assigned_at ? formatDistanceToNow(new Date(assignment.assigned_at)) + " ago" : "N/A"}</span>
                </div>
            </div>
            <div className="war-card-footer">
                <span className={`war-badge ${isActive ? "war-badge-success" : assignment.status === "suspended" ? "war-badge-warning" : "war-badge-danger"}`}>
                    {assignment.status.toUpperCase()}
                </span>
                {isActive && (
                    <button className="war-btn-ghost war-text-sm war-text-danger" onClick={() => onRevoke(assignment)}>Revoke</button>
                )}
            </div>
        </div>
    );
};

export default AssignmentCard;
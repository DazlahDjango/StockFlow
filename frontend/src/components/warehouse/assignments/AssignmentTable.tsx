import { User, Shield, MoreVertical } from "lucide-react";
import type { Assignment } from "@/types/warehouse";
import AssignmentRoleBadge from "../common/AssignmentRoleBadge";
import { formatDistanceToNow } from "date-fns";

interface AssignmentTableProps {
    data: Assignment[];
    onEditRole: (a: Assignment) => void;
    onStatus: (a: Assignment) => void;
    onRevoke: (a: Assignment) => void;
}

export const AssignmentTable = ({ data, onEditRole, onStatus, onRevoke }: AssignmentTableProps) => {
    return (
        <div className="war-table-wrap">
            <table className="war-table">
                <thead>
                    <tr>
                        <th>User</th>
                        <th>Role</th>
                        <th>Status</th>
                        <th>Assigned</th>
                        <th className="war-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {data.map((assignment) => (
                        <tr key={assignment.id}>
                            <td>
                                <div className="war-table-cell-main">
                                    <div className="war-table-icon"><User size={16} /></div>
                                    <div>
                                        <div className="war-table-link">{assignment.user_name || "Unknown"}</div>
                                        <div className="war-table-subtext">{assignment.user_email}</div>
                                    </div>
                                </div>
                            </td>
                            <td><AssignmentRoleBadge role={assignment.role} /></td>
                            <td>
                                <span className={`war-badge ${assignment.status === "active" ? "war-badge-success" : assignment.status === "suspended" ? "war-badge-warning" : "war-badge-danger"}`}>
                                    {assignment.status.toUpperCase()}
                                </span>
                            </td>
                            <td className="war-text-muted text-sm">
                                {assignment.assigned_at ? formatDistanceToNow(new Date(assignment.assigned_at)) + " ago" : "N/A"}
                            </td>
                            <td className="war-text-right">
                                <div className="war-table-actions">
                                    <button className="war-icon-btn" onClick={() => onEditRole(assignment)} title="Edit Role"><Shield size={16} /></button>
                                    <button className="war-icon-btn" onClick={() => onStatus(assignment)} title="Suspend/Resume"><MoreVertical size={16} /></button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default AssignmentTable;
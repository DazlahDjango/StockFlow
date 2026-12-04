import type { ReactNode } from "react";
import { Box } from "lucide-react";

interface WarehouseEmptyStateProps {
    title: string;
    description: string;
    icon?: ReactNode;
    action?: ReactNode;
}

export const WarehouseEmptyState = ({ title, description, icon, action }: WarehouseEmptyStateProps) => {
    return (
        <div className="war-empty-state">
            <div className="war-empty-icon">
                {icon || <Box size={24} />}
            </div>
            <h3 className="war-empty-title">{title}</h3>
            <p className="war-empty-desc">{description}</p>
            {action && <div className="war-empty-action">{action}</div>}
        </div>
    );
};

export default WarehouseEmptyState;
import { type FC, type ReactNode } from "react";
import { PackageOpen } from "lucide-react";

interface InventoryEmptyStateProps {
    title: string;
    description: string;
    icon?: ReactNode;
    actionLabel?: string;
    onAction?: () => void;
}

export const InventoryEmptyState: FC<InventoryEmptyStateProps> = ({
    title,
    description,
    icon = <PackageOpen size={48} className="inv-text-muted" />,
    actionLabel,
    onAction,
}) => {
    return (
        <div className="inv-empty-state">
            <div className="inv-empty-state-icon">{icon}</div>
            <h3 className="inv-empty-state-title">{title}</h3>
            <p className="inv-empty-state-description">{description}</p>
            {actionLabel && onAction && (
                <button type="button" className="inv-btn inv-btn-primary inv-mt-4" onClick={onAction}>
                    {actionLabel}
                </button>
            )}
        </div>
    );
};

export default InventoryEmptyState;
// frontend/src/components/reporting/activity/ActivityFeedActionIcon.tsx

import { User, Package, ShoppingCart, Activity, Truck, Warehouse, Bell, FileText, Boxes } from "lucide-react";

export interface ActivityFeedActionIconProps {
    source: string;
    action?: string;
    size?: number;
    className?: string;
}

const ActivityFeedActionIcon = ({ source, size = 14, className = "" }: ActivityFeedActionIconProps) => {
    const iconProps = { size, className: `rpt-activity-icon ${className}`.trim() };
    switch (source) {
        case "accounts":
        case "tenants":
            return <User {...iconProps} />;
        case "catalog":
            return <Package {...iconProps} />;
        case "warehouse":
            return <Warehouse {...iconProps} />;
        case "suppliers":
            return <Truck {...iconProps} />;
        case "procurement":
            return <ShoppingCart {...iconProps} />;
        case "inventory":
            return <Boxes {...iconProps} />;
        case "sales":
            return <Activity {...iconProps} />;
        case "reporting":
            return <FileText {...iconProps} />;
        default:
            return <Bell {...iconProps} />;
    }
};

export default ActivityFeedActionIcon;
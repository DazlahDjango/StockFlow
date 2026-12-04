import React, { type ReactNode } from "react";

interface SidebarGroupProps {
    label: string;
    children: ReactNode;
}

export const SidebarGroup: React.FC<SidebarGroupProps> = ({ label, children }) => {
    return (
        <div className="sf-sidebar-group">
            <span className="sf-sidebar-group-label">{label}</span>
            <div className="sf-sidebar-group-items">{children}</div>
        </div>
    );
};

export default SidebarGroup;
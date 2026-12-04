import React from "react";
import { NavLink } from "react-router-dom";
import type { IconType } from "react-icons";

interface SidebarItemProps {
    label: string;
    to: string;
    icon: IconType;
    end?: boolean;
}

export const SidebarItem: React.FC<SidebarItemProps> = ({ label, to, icon: Icon, end }) => {
    return (
        <NavLink
            to={to}
            end={end}
            className={({ isActive }) => `sf-sidebar-item ${isActive ? "sf-sidebar-item-active" : ""}`}
        >
            <span className="sf-sidebar-icon"><Icon size={18} /></span>
            <span className="sf-sidebar-label">{label}</span>
        </NavLink>
    );
};

export default SidebarItem;
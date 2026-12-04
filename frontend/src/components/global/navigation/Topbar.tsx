import React from "react";
import { LuMenu, LuSearch } from "react-icons/lu";
import UserMenu from "./UserMenu";
import NotificationMenu from "./NotificationMenu";

interface TopbarProps {
    onToggleSidebar: () => void;
}

export const Topbar: React.FC<TopbarProps> = ({ onToggleSidebar }) => {
    return (
        <header className="sf-topbar">
            <div className="sf-topbar-left">
                <button className="sf-icon-btn sf-menu-toggle" onClick={onToggleSidebar}>
                    <LuMenu size={20} />
                </button>

                <div className="sf-topbar-search">
                    <LuSearch size={18} className="sf-text-muted" />
                    <input type="text" placeholder="Search anything..." className="sf-topbar-search-input" />
                </div>
            </div>

            <div className="sf-topbar-right">
                <NotificationMenu />
                <UserMenu />
            </div>
        </header>
    );
};

export default Topbar;
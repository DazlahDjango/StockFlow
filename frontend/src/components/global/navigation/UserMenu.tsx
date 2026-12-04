import React, { useState, useRef, useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import { LuUser, LuSettings, LuLogOut, LuShield } from "react-icons/lu";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { useAuth } from "@/hooks/accounts/useAuth"; // Assuming you have a logout hook
import { accountsPaths } from "@/constants/routes/accounts";
import { UserAvatar } from "@/components/accounts/common";

export const UserMenu: React.FC = () => {
    const [isOpen, setIsOpen] = useState(false);
    const menuRef = useRef<HTMLDivElement>(null);
    const { user } = useCurrentUser();
    const { logout } = useAuth(); // Hook for logging out
    const { slug } = useParams<{ slug: string }>();
    const tenantSlug = slug || "";

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    if (!user) return null;

    const handleLogout = async () => {
        await logout(tenantSlug);
        // React Router will handle redirect via the auth context
    };

    return (
        <div className="sf-user-menu" ref={menuRef}>
            <button className="sf-user-menu-trigger" onClick={() => setIsOpen(!isOpen)}>
                <UserAvatar user={user} size="sm" />
            </button>

            {isOpen && (
                <div className="sf-user-menu-dropdown">
                    <div className="sf-user-menu-header">
                        <p className="sf-user-menu-name">{user.first_name} {user.last_name}</p>
                        <p className="sf-user-menu-email">{user.email}</p>
                    </div>

                    <div className="sf-user-menu-divider" />

                    <Link to={accountsPaths.profile(tenantSlug)} className="sf-user-menu-item" onClick={() => setIsOpen(false)}>
                        <LuUser size={16} /> Profile
                    </Link>
                    <Link to={accountsPaths.security(tenantSlug)} className="sf-user-menu-item" onClick={() => setIsOpen(false)}>
                        <LuShield size={16} /> Security
                    </Link>
                    <Link to={accountsPaths.preferences(tenantSlug)} className="sf-user-menu-item" onClick={() => setIsOpen(false)}>
                        <LuSettings size={16} /> Preferences
                    </Link>

                    <div className="sf-user-menu-divider" />

                    <button className="sf-user-menu-item sf-text-danger" onClick={handleLogout}>
                        <LuLogOut size={16} /> Sign out
                    </button>
                </div>
            )}
        </div>
    );
};

export default UserMenu;
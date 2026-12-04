import React, { useState, useRef, useEffect } from "react";
import { LuBell, LuCheck } from "react-icons/lu";

export const NotificationMenu: React.FC = () => {
    const [isOpen, setIsOpen] = useState(false);
    const menuRef = useRef<HTMLDivElement>(null);
    // Mock data for now
    const unreadCount = 0;

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    return (
        <div className="sf-notif-menu" ref={menuRef}>
            <button className="sf-icon-btn" onClick={() => setIsOpen(!isOpen)}>
                <LuBell size={20} />
                {unreadCount > 0 && <span className="sf-notif-badge">{unreadCount}</span>}
            </button>

            {isOpen && (
                <div className="sf-notif-dropdown">
                    <div className="sf-notif-header">
                        <h3>Notifications</h3>
                    </div>

                    <div className="sf-notif-body">
                        <div className="sf-notif-empty">
                            <LuCheck size={32} className="sf-text-muted" />
                            <p>You're all caught up!</p>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default NotificationMenu;
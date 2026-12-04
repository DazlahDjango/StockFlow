import React from "react";
import type { User } from "@/types/accounts";

interface UserAvatarProps {
    user: Pick<User, "first_name" | "last_name" | "username" | "avatar">;
    size?: "sm" | "md" | "lg" | "xl";
}

export const UserAvatar: React.FC<UserAvatarProps> = ({ user, size = "md" }) => {
    const sizeClasses = {
        sm: "w-8 h-8 text-xs",
        md: "w-10 h-10 text-sm",
        lg: "w-16 h-16 text-lg",
        xl: "w-24 h-24 text-2xl",
    };

    const initials = `${user.first_name?.[0] || ""}${user.last_name?.[0] || ""}`.toUpperCase() || user.username?.[0]?.toUpperCase() || "?";

    if (user.avatar) {
        return (
            <img
                src={user.avatar}
                alt={`${user.username}'s avatar`}
                className={`rounded-full object-cover ${sizeClasses[size]}`}
                style={{ border: "1px solid var(--sf-border)" }}
            />
        );
    }

    return (
        <div
            className={`rounded-full flex items-center justify-center font-semibold ${sizeClasses[size]}`}
            style={{ backgroundColor: "var(--sf-primary)", color: "#FFFFFF" }}
        >
            {initials}
        </div>
    );
};

export default UserAvatar;
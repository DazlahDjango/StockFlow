import React from "react";

interface LastSeenTextProps {
    dateString: string | null;
    fallback?: string;
}

export const LastSeenText: React.FC<LastSeenTextProps> = ({ dateString, fallback = "Never" }) => {
    if (!dateString) return <span style={{ color: "var(--sf-text-muted)", fontSize: "12px" }}>{fallback}</span>;

    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now.getTime() - date.getTime()) / 1000);

    let timeAgo = "";
    if (diffInSeconds < 60) timeAgo = "Just now";
    else if (diffInSeconds < 3600) timeAgo = `${Math.floor(diffInSeconds / 60)}m ago`;
    else if (diffInSeconds < 86400) timeAgo = `${Math.floor(diffInSeconds / 3600)}h ago`;
    else if (diffInSeconds < 604800) timeAgo = `${Math.floor(diffInSeconds / 86400)}d ago`;
    else timeAgo = date.toLocaleDateString();

    return (
        <span title={date.toLocaleString()} style={{ color: "var(--sf-text-muted)", fontSize: "12px", cursor: "help" }}>
            {timeAgo}
        </span>
    );
};

export default LastSeenText;
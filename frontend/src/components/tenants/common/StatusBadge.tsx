type StatusBadgeProps = {
    status: string;
    label?: string;
};

const VARIANT_BY_STATUS: Record<string, string> = {
    active: "sf-badge sf-badge--success",
    verified: "sf-badge sf-badge--success",
    accepted: "sf-badge sf-badge--success",
    success: "sf-badge sf-badge--success",
    pending: "sf-badge sf-badge--warning",
    invited: "sf-badge sf-badge--warning",
    suspended: "sf-badge sf-badge--danger",
    failed: "sf-badge sf-badge--danger",
    declined: "sf-badge sf-badge--danger",
    revoked: "sf-badge sf-badge--danger",
    removed: "sf-badge sf-badge--muted",
    archived: "sf-badge sf-badge--muted",
    expired: "sf-badge sf-badge--muted",
};

const humanize = (value: string): string => {
    const normalized = value.replace(/_/g, " ").trim();
    return normalized.length === 0 ? value : normalized.charAt(0).toUpperCase() + normalized.slice(1);
};

export const StatusBadge = ({ status, label }: StatusBadgeProps) => {
    const variant = VARIANT_BY_STATUS[status.toLowerCase()] ?? "sf-badge sf-badge--neutral";
    return <span className={variant}>{label ?? humanize(status)}</span>;
};
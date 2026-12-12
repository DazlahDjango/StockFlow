// frontend/src/components/suppliers/quotas/QuotaUsageBar.tsx

interface QuotaUsageBarProps {
    used: number;
    limit: number;
    label?: string;
    showText?: boolean;
}

const QuotaUsageBar = ({ used, limit, label, showText = true }: QuotaUsageBarProps) => {
    const percentage = limit > 0 ? Math.min((used / limit) * 100, 100) : 0;

    let colorClass = "sup-usage-bar__fill--success";
    if (percentage >= 90) colorClass = "sup-usage-bar__fill--danger";
    else if (percentage >= 75) colorClass = "sup-usage-bar__fill--warning";

    return (
        <div className="sup-usage-bar">
            {label && <div className="sup-usage-bar__label">{label}</div>}
            <div className="sup-usage-bar__track">
                <div
                    className={`sup-usage-bar__fill ${colorClass}`}
                    style={{ width: `${percentage}%` }}
                />
            </div>
            {showText && (
                <div className="sup-usage-bar__text">
                    {used} / {limit} used ({Math.round(percentage)}%)
                </div>
            )}
        </div>
    );
};

export default QuotaUsageBar;
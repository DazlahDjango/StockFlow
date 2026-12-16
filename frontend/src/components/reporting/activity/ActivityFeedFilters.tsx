import FilterChip from "../common/FilterChip";
import FilterChipGroup from "../common/FilterChipGroup";

export interface ActivityFeedFilterValues {
    source?: string;
    action?: string;
    targetType?: string;
    targetId?: string;
    isRead?: boolean;
}

export interface ActivityFeedFiltersProps {
    values: ActivityFeedFilterValues;
    onChange: (next: ActivityFeedFilterValues) => void;
    onClear?: () => void;
    className?: string;
}

const SOURCE_OPTIONS = [
    "accounts", "tenants", "catalog", "warehouse", "suppliers", "procurement", "inventory", "sales", "reporting",
];

const ActivityFeedFilters = ({ values, onChange, onClear, className = "" }: ActivityFeedFiltersProps) => {
    const activeCount = Object.values(values).filter((v) => v !== undefined && v !== "").length;
    const update = <K extends keyof ActivityFeedFilterValues>(key: K, value: ActivityFeedFilterValues[K]) => {
        onChange({ ...values, [key]: value });
    };
    return (
        <div className={`rpt-activity-filters ${className}`.trim()}>
            <div className="rpt-activity-filters__controls">
                <select className="rpt-select" value={values.source ?? ""} onChange={(e) => update("source", e.target.value || undefined)} aria-label="Source">
                    <option value="">All sources</option>
                    {SOURCE_OPTIONS.map((source) => (
                        <option key={source} value={source}>{source}</option>
                    ))}
                </select>
                <input
                    type="text"
                    className="rpt-input"
                    placeholder="Action"
                    value={values.action ?? ""}
                    onChange={(e) => update("action", e.target.value || undefined)}
                    aria-label="Action"
                />
                <input
                    type="text"
                    className="rpt-input"
                    placeholder="Target type"
                    value={values.targetType ?? ""}
                    onChange={(e) => update("targetType", e.target.value || undefined)}
                    aria-label="Target type"
                />
                <input
                    type="text"
                    className="rpt-input"
                    placeholder="Target ID"
                    value={values.targetId ?? ""}
                    onChange={(e) => update("targetId", e.target.value || undefined)}
                    aria-label="Target ID"
                />
                <select
                    className="rpt-select"
                    value={values.isRead === undefined ? "" : values.isRead ? "read" : "unread"}
                    onChange={(e) => update("isRead", e.target.value === "" ? undefined : e.target.value === "read")}
                    aria-label="Read status"
                >
                    <option value="">Any status</option>
                    <option value="unread">Unread</option>
                    <option value="read">Read</option>
                </select>
            </div>
            {activeCount > 0 && (
                <FilterChipGroup label="Filters" count={activeCount} onClear={onClear}>
                    {values.source && <FilterChip label={`Source: ${values.source}`} onRemove={() => update("source", undefined)} />}
                    {values.action && <FilterChip label={`Action: ${values.action}`} onRemove={() => update("action", undefined)} />}
                    {values.targetType && <FilterChip label={`Target: ${values.targetType}`} onRemove={() => update("targetType", undefined)} />}
                    {values.targetId && <FilterChip label={`Target ID: ${values.targetId}`} onRemove={() => update("targetId", undefined)} />}
                    {values.isRead !== undefined && <FilterChip label={values.isRead ? "Read" : "Unread"} onRemove={() => update("isRead", undefined)} />}
                </FilterChipGroup>
            )}
        </div>
    );
};

export default ActivityFeedFilters;
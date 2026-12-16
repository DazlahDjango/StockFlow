// frontend/src/components/reporting/reports/ReportCategoryTabs.tsx

export interface ReportCategoryTabsProps {
    categories: string[];
    active: string;
    counts?: Record<string, number>;
    onChange: (category: string) => void;
    className?: string;
}

const ReportCategoryTabs = ({ categories, active, counts = {}, onChange, className = "" }: ReportCategoryTabsProps) => (
    <div className={`rpt-category-tabs ${className}`.trim()} role="tablist">
        {categories.map((category) => (
            <button
                key={category}
                type="button"
                role="tab"
                aria-selected={active === category}
                className={`rpt-category-tab ${active === category ? "rpt-category-tab--active" : ""}`.trim()}
                onClick={() => onChange(category)}
            >
                <span className="rpt-category-tab__label">{category}</span>
                {counts[category] !== undefined && <span className="rpt-category-tab__count">{counts[category]}</span>}
            </button>
        ))}
    </div>
);

export default ReportCategoryTabs;
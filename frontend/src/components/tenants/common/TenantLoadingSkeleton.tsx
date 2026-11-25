const SKELETON_ROWS = [1, 2, 3, 4];

export const TenantLoadingSkeleton = () => {
    return (
        <div className="sf-loading" role="status" aria-live="polite" aria-label="Loading tenant">
            <div className="sf-loading__header">
                <div className="sf-skeleton sf-skeleton--title" />
                <div className="sf-skeleton sf-skeleton--subtitle" />
            </div>
            <div className="sf-loading__grid">
                {SKELETON_ROWS.map((row) => <div key={row} className="sf-skeleton sf-skeleton--card" />)}
            </div>
        </div>
    );
};
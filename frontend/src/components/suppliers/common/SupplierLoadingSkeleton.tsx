// frontend/src/components/suppliers/common/SupplierLoadingSkeleton.tsx

interface SupplierLoadingSkeletonProps {
    rows?: number;
    type?: "table" | "card";
}

const SupplierLoadingSkeleton = ({ rows = 5, type = "table" }: SupplierLoadingSkeletonProps) => {
    if (type === "card") {
        return (
            <div className="sup-skeleton-grid">
                {Array.from({ length: rows }).map((_, i) => (
                    <div key={i} className="sup-skeleton-card">
                        <div className="sup-skeleton sup-skeleton--circle" style={{ width: 40, height: 40 }} />
                        <div className="sup-skeleton sup-skeleton--text" style={{ width: "60%", marginTop: 16 }} />
                        <div className="sup-skeleton sup-skeleton--text" style={{ width: "40%", marginTop: 8 }} />
                    </div>
                ))}
            </div>
        );
    }

    return (
        <div className="sup-skeleton-table">
            <div className="sup-skeleton sup-skeleton--header" />
            {Array.from({ length: rows }).map((_, i) => (
                <div key={i} className="sup-skeleton-row">
                    <div className="sup-skeleton sup-skeleton--text" style={{ width: "20%" }} />
                    <div className="sup-skeleton sup-skeleton--text" style={{ width: "30%" }} />
                    <div className="sup-skeleton sup-skeleton--text" style={{ width: "15%" }} />
                    <div className="sup-skeleton sup-skeleton--text" style={{ width: "15%" }} />
                </div>
            ))}
        </div>
    );
};

export default SupplierLoadingSkeleton;
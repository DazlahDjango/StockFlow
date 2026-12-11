// frontend/src/components/sales/common/SalesSkeleton.tsx

interface SalesSkeletonProps {
    variant?: "table" | "card" | "detail" | "stat" | "row";
    count?: number;
    className?: string;
}

export const SalesSkeleton = ({ variant = "row", count = 1, className = "" }: SalesSkeletonProps) => {
    const renderSkeleton = (key: number) => {
        switch (variant) {
            case "table":
                return <div key={key} className="sls-skeleton-table-row" />;
            case "card":
                return <div key={key} className="sls-skeleton-card" />;
            case "stat":
                return <div key={key} className="sls-skeleton-stat" />;
            case "detail":
                return <div key={key} className="sls-skeleton-detail" />;
            case "row":
            default:
                return <div key={key} className="sls-skeleton-row" />;
        }
    };

    return (
        <div className={`sls-skeleton-container ${className}`} aria-hidden="true">
            {Array.from({ length: count }).map((_, i) => renderSkeleton(i))}
        </div>
    );
};

export default SalesSkeleton;
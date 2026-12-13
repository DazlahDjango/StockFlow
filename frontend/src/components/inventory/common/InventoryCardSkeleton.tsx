import { type FC } from "react";

interface InventoryCardSkeletonProps {
    count?: number;
}

export const InventoryCardSkeleton: FC<InventoryCardSkeletonProps> = ({ count = 4 }) => {
    return (
        <div className="inv-grid-cards inv-animate-pulse">
            {Array.from({ length: count }).map((_, i) => (
                <div key={i} className="inv-card">
                    <div className="inv-flex inv-justify-between inv-items-center inv-mb-4">
                        <div className="inv-skeleton-line inv-w-32" />
                        <div className="inv-skeleton-line inv-w-16" />
                    </div>
                    <div className="inv-skeleton-line inv-w-full inv-mb-2" />
                    <div className="inv-skeleton-line inv-w-3/4" />
                </div>
            ))}
        </div>
    );
};

export default InventoryCardSkeleton;
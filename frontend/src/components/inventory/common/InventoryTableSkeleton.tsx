import { type FC } from "react";

interface InventoryTableSkeletonProps {
    rows?: number;
    columns?: number;
}

export const InventoryTableSkeleton: FC<InventoryTableSkeletonProps> = ({ rows = 5, columns = 6 }) => {
    return (
        <div className="inv-table-container inv-animate-pulse">
            <table className="inv-table">
                <thead>
                    <tr>
                        {Array.from({ length: columns }).map((_, i) => (
                            <th key={i}><div className="inv-skeleton-line inv-w-24" /></th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {Array.from({ length: rows }).map((_, i) => (
                        <tr key={i} className="inv-table-row">
                            {Array.from({ length: columns }).map((_, j) => (
                                <td key={j}><div className="inv-skeleton-line inv-w-full" /></td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default InventoryTableSkeleton;
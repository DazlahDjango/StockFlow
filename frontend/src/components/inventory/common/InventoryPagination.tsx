import { type FC } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

interface InventoryPaginationProps {
    page: number;
    totalPages: number;
    totalCount: number;
    hasNext: boolean;
    hasPrevious: boolean;
    onPageChange: (page: number) => void;
}

export const InventoryPagination: FC<InventoryPaginationProps> = ({
    page,
    totalPages,
    totalCount,
    hasNext,
    hasPrevious,
    onPageChange,
}) => {
    if (totalPages <= 1) return null;

    return (
        <div className="inv-pagination">
            <div className="inv-text-sm inv-text-muted">
                Showing page <span className="inv-font-medium inv-text-primary">{page}</span> of <span className="inv-font-medium inv-text-primary">{totalPages}</span> ({totalCount} total)
            </div>
            <div className="inv-flex inv-gap-2">
                <button
                    type="button"
                    className="inv-btn inv-btn-secondary inv-btn-sm"
                    onClick={() => onPageChange(page - 1)}
                    disabled={!hasPrevious}
                >
                    <ChevronLeft size={16} /> Previous
                </button>
                <button
                    type="button"
                    className="inv-btn inv-btn-secondary inv-btn-sm"
                    onClick={() => onPageChange(page + 1)}
                    disabled={!hasNext}
                >
                    Next <ChevronRight size={16} />
                </button>
            </div>
        </div>
    );
};

export default InventoryPagination;
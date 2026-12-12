// frontend/src/components/suppliers/common/SupplierPagination.tsx

import { LuChevronLeft, LuChevronRight } from "react-icons/lu";

interface SupplierPaginationProps {
    page: number;
    pageSize: number;
    totalCount: number;
    totalPages: number;
    onPageChange: (page: number) => void;
}

const SupplierPagination = ({ page, pageSize, totalCount, totalPages, onPageChange }: SupplierPaginationProps) => {
    if (totalCount === 0) return null;

    const startItem = (page - 1) * pageSize + 1;
    const endItem = Math.min(page * pageSize, totalCount);

    return (
        <div className="sup-pagination">
            <span className="sup-pagination__info">
                Showing <strong>{startItem}</strong> to <strong>{endItem}</strong> of <strong>{totalCount}</strong> suppliers
            </span>
            <div className="sup-pagination__controls">
                <button
                    type="button"
                    className="sup-btn sup-btn--secondary sup-btn--icon"
                    onClick={() => onPageChange(page - 1)}
                    disabled={page <= 1}
                    aria-label="Previous page"
                >
                    <LuChevronLeft size={16} />
                </button>
                <span className="sup-pagination__pages">
                    Page {page} of {totalPages}
                </span>
                <button
                    type="button"
                    className="sup-btn sup-btn--secondary sup-btn--icon"
                    onClick={() => onPageChange(page + 1)}
                    disabled={page >= totalPages}
                    aria-label="Next page"
                >
                    <LuChevronRight size={16} />
                </button>
            </div>
        </div>
    );
};

export default SupplierPagination;
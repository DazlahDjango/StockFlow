// frontend/src/components/reporting/common/PaginationBar.tsx

import { LuChevronLeft, LuChevronRight } from "react-icons/lu";

export interface PaginationBarProps {
    page: number;
    pages: number;
    totalCount?: number;
    onPageChange: (page: number) => void;
    className?: string;
}

const PaginationBar = ({ page, pages, totalCount, onPageChange, className = "" }: PaginationBarProps) => {
    if (pages <= 1) return null;
    return (
        <div className={`rpt-pagination ${className}`.trim()}>
            <span className="rpt-pagination__summary">
                Page {page} of {pages}{typeof totalCount === "number" ? ` · ${totalCount} total` : ""}
            </span>
            <div className="rpt-pagination__controls">
                <button type="button" className="rpt-icon-btn" onClick={() => onPageChange(page - 1)} disabled={page <= 1} aria-label="Previous page">
                    <LuChevronLeft size={16} />
                </button>
                <button type="button" className="rpt-icon-btn" onClick={() => onPageChange(page + 1)} disabled={page >= pages} aria-label="Next page">
                    <LuChevronRight size={16} />
                </button>
            </div>
        </div>
    );
};

export default PaginationBar;
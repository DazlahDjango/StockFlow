// frontend/src/components/suppliers/suppliers/SupplierList.tsx

import type { SupplierListItem } from "@/types/suppliers";
import SupplierCard from "./SupplierCard";
import SupplierTable from "./SupplierTable";
import { SupplierEmptyState, SupplierLoadingSkeleton, SupplierPagination } from "../common";
import { LuTruck } from "react-icons/lu";

interface SupplierListProps {
    suppliers: SupplierListItem[];
    viewMode: "table" | "grid";
    loading: boolean;
    pagination: { page: number; pageSize: number; count: number; pages: number };
    onPageChange: (page: number) => void;
    onDelete?: (supplier: SupplierListItem) => void;
    onCreateClick?: () => void;
}

const SupplierList = ({
    suppliers,
    viewMode,
    loading,
    pagination,
    onPageChange,
    onDelete,
    onCreateClick
}: SupplierListProps) => {
    if (loading && suppliers.length === 0) {
        return <SupplierLoadingSkeleton type={viewMode === "table" ? "table" : "card"} rows={5} />;
    }

    if (!loading && suppliers.length === 0) {
        return (
            <SupplierEmptyState
                icon={<LuTruck size={32} />}
                title="No suppliers found"
                description="Get started by adding your first supplier to the system."
                action={
                    <button type="button" className="sup-btn sup-btn--primary" onClick={onCreateClick}>
                        Add Supplier
                    </button>
                }
            />
        );
    }

    return (
        <div className="sup-list">
            {viewMode === "table" ? (
                <SupplierTable suppliers={suppliers} onDelete={onDelete} />
            ) : (
                <div className="sup-grid">
                    {suppliers.map((supplier) => (
                        <SupplierCard key={supplier.id} supplier={supplier} />
                    ))}
                </div>
            )}

            {pagination.pages > 1 && (
                <SupplierPagination
                    page={pagination.page}
                    pageSize={pagination.pageSize}
                    totalCount={pagination.count}
                    totalPages={pagination.pages}
                    onPageChange={onPageChange}
                />
            )}
        </div>
    );
};

export default SupplierList;
// frontend/src/pages/suppliers/SuppliersPage.tsx

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSuppliers } from "@/hooks/suppliers";
import { SupplierList, SupplierFilters } from "@/components/suppliers/suppliers";
import { LuPlus, LuLayoutGrid, LuList } from "react-icons/lu";

const SuppliersPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const navigate = useNavigate();
    const { items, pagination, filters, loading, list, updateFilters, reset } = useSuppliers(tenantSlug);
    const [viewMode, setViewMode] = useState<"table" | "grid">("table");

    const handlePageChange = (page: number) => {
        list({ ...filters, page });
    };

    return (
        <div className="sup-page">
            <div className="sup-page__header">
                <div>
                    <h1 className="sup-page__title">Suppliers</h1>
                    <p className="sup-page__desc">Manage your vendor directory and procurement relationships.</p>
                </div>
                <button
                    type="button"
                    className="sup-btn sup-btn--primary"
                    onClick={() => navigate("new")}
                >
                    <LuPlus size={16} /> Add Supplier
                </button>
            </div>

            <div className="sup-page__toolbar">
                <SupplierFilters
                    filters={filters as any}
                    onUpdateFilters={(f) => {
                        updateFilters(f as any);
                        list({ ...f, page: 1 });
                    }}
                    onResetFilters={() => {
                        reset();
                        list({ page: 1 });
                    }}
                />

                <div className="sup-flex-align-center sup-gap-2">
                    <button
                        type="button"
                        className={`sup-icon-btn ${viewMode === "table" ? "sup-icon-btn--active" : ""}`}
                        onClick={() => setViewMode("table")}
                    >
                        <LuList size={16} />
                    </button>
                    <button
                        type="button"
                        className={`sup-icon-btn ${viewMode === "grid" ? "sup-icon-btn--active" : ""}`}
                        onClick={() => setViewMode("grid")}
                    >
                        <LuLayoutGrid size={16} />
                    </button>
                </div>
            </div>

            <SupplierList
                suppliers={items}
                viewMode={viewMode}
                loading={loading}
                pagination={pagination}
                onPageChange={handlePageChange}
                onCreateClick={() => navigate("new")}
            />
        </div>
    );
};

export default SuppliersPage;
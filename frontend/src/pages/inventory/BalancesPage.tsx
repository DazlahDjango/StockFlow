import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useBalances } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { BalanceList, BalanceFilters, StockLookupWidget } from "@/components/inventory/balances";
import { InventoryPagination, InventoryScopeGuard } from "@/components/inventory/common";
import { LayoutGrid, List } from "lucide-react";

export const BalancesPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { balances, loading, meta, load } = useBalances(tenantSlug);

    const [search, setSearch] = useState("");
    const [stockFilter, setStockFilter] = useState("");

    const filteredBalances = balances.filter(b => {
        if (search && !b.product.toLowerCase().includes(search.toLowerCase()) && !b.warehouse.toLowerCase().includes(search.toLowerCase())) return false;
        if (stockFilter === "in_stock" && Number(b.quantity_on_hand) === 0) return false;
        if (stockFilter === "out_of_stock" && Number(b.quantity_on_hand) > 0) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Stock Balances</h1>
                        <p className="inv-text-secondary inv-mt-1">Current on-hand and reserved quantities per warehouse.</p>
                    </div>
                    <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                        {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                    </button>
                </div>

                <StockLookupWidget tenantSlug={tenantSlug} />

                <BalanceFilters
                    search={search} onSearchChange={setSearch}
                    warehouseFilter="" onWarehouseChange={() => { }}
                    stockFilter={stockFilter} onStockChange={setStockFilter}
                />

                <BalanceList balances={filteredBalances} viewMode={viewMode} loading={loading} />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(_p) => load()}
                />
            </div>
        </InventoryScopeGuard>
    );
};

export default BalancesPage;
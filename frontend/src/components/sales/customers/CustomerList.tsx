// frontend/src/components/sales/customers/CustomerList.tsx

import { CustomerCard } from "./CustomerCard";
import { CustomerTable } from "./CustomerTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { CustomerListItem } from "@/types/sales";

interface CustomerListProps {
    items: CustomerListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onEdit: (id: string) => void;
    onBlacklist: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const CustomerList = ({ items, isLoading, viewMode, onView, onEdit, onBlacklist, emptyAction }: CustomerListProps) => {
    if (isLoading) {
        return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    }

    if (items.length === 0) {
        return (
            <SalesEmptyState
                title="No customers yet"
                description="Add your first customer to start creating orders."
                action={emptyAction}
            />
        );
    }

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((customer) => (
                    <CustomerCard key={customer.id} customer={customer} onView={onView} onEdit={onEdit} />
                ))}
            </div>
        );
    }

    return (
        <CustomerTable
            items={items}
            isLoading={isLoading}
            onView={onView}
            onEdit={onEdit}
            onBlacklist={onBlacklist}
            emptyAction={emptyAction}
        />
    );
};

export default CustomerList;
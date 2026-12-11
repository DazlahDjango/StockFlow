// frontend/src/components/sales/customers/CustomerContactList.tsx

import { CustomerContactCard } from "./CustomerContactCard";
import { CustomerContactTable } from "./CustomerContactTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { CustomerContactListItem } from "@/types/sales";

interface CustomerContactListProps {
    items: CustomerContactListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onEdit: (id: string) => void;
    onSetPrimary: (id: string) => void;
    onDeactivate: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const CustomerContactList = ({ items, isLoading, viewMode, onEdit, onSetPrimary, onDeactivate, emptyAction }: CustomerContactListProps) => {
    if (isLoading) {
        return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={3} />;
    }

    if (items.length === 0) {
        return (
            <SalesEmptyState
                title="No contacts yet"
                description="Add a contact person to this customer."
                action={emptyAction}
            />
        );
    }

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((contact) => (
                    <CustomerContactCard key={contact.id} contact={contact} onEdit={onEdit} />
                ))}
            </div>
        );
    }

    return (
        <CustomerContactTable
            items={items}
            isLoading={isLoading}
            onEdit={onEdit}
            onSetPrimary={onSetPrimary}
            onDeactivate={onDeactivate}
        />
    );
};

export default CustomerContactList;
// frontend/src/components/sales/orders/OrderList.tsx

import { OrderCard } from "./OrderCard";
import { OrderTable } from "./OrderTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { SalesOrderListItem } from "@/types/sales";

interface OrderListProps {
    items: SalesOrderListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onEdit: (id: string) => void;
    onConfirm: (id: string) => void;
    onCancel: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const OrderList = ({ items, isLoading, viewMode, onView, onEdit, onConfirm, onCancel, emptyAction }: OrderListProps) => {
    if (isLoading) {
        return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    }

    if (items.length === 0) {
        return <SalesEmptyState title="No orders yet" description="Create a new sales order to get started." action={emptyAction} />;
    }

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((order) => (
                    <OrderCard key={order.id} order={order} onView={onView} onEdit={onEdit} />
                ))}
            </div>
        );
    }

    return <OrderTable items={items} isLoading={isLoading} onView={onView} onEdit={onEdit} onConfirm={onConfirm} onCancel={onCancel} emptyAction={emptyAction} />;
};

export default OrderList;
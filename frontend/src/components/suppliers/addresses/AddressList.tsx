// frontend/src/components/suppliers/addresses/AddressList.tsx

import type { SupplierAddressListItem } from "@/types/suppliers";
import AddressCard from "./AddressCard";
import AddressTable from "./AddressTable";
import { SupplierEmptyState, SupplierLoadingSkeleton } from "../common";
import { LuMapPin } from "react-icons/lu";

interface AddressListProps {
    addresses: SupplierAddressListItem[];
    viewMode?: "table" | "grid";
    loading?: boolean;
    onEdit?: (address: SupplierAddressListItem) => void;
    onDelete?: (address: SupplierAddressListItem) => void;
    onSetDefault?: (address: SupplierAddressListItem) => void;
    onCreateClick?: () => void;
}

const AddressList = ({
    addresses,
    viewMode = "grid",
    loading = false,
    onEdit,
    onDelete,
    onSetDefault,
    onCreateClick
}: AddressListProps) => {
    if (loading) {
        return <SupplierLoadingSkeleton type={viewMode === "table" ? "table" : "card"} rows={3} />;
    }

    if (addresses.length === 0) {
        return (
            <SupplierEmptyState
                icon={<LuMapPin size={32} />}
                title="No addresses"
                description="Add billing, shipping, or warehouse addresses for this supplier."
                action={
                    <button type="button" className="sup-btn sup-btn--primary" onClick={onCreateClick}>
                        Add Address
                    </button>
                }
            />
        );
    }

    return (
        <div className="sup-list">
            {viewMode === "table" ? (
                <AddressTable addresses={addresses} onEdit={onEdit} onDelete={onDelete} onSetDefault={onSetDefault} />
            ) : (
                <div className="sup-grid">
                    {addresses.map((address) => (
                        <AddressCard key={address.id} address={address} />
                    ))}
                </div>
            )}
        </div>
    );
};

export default AddressList;
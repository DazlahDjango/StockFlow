// frontend/src/components/suppliers/addresses/AddressTypeBadge.tsx

import type { SupplierAddressType } from "@/types/suppliers";

interface AddressTypeBadgeProps {
    type: SupplierAddressType;
}

const ADDRESS_TYPE_LABELS: Record<SupplierAddressType, string> = {
    billing: "Billing",
    shipping: "Shipping",
    registered: "Registered",
    warehouse: "Warehouse",
    returns: "Returns",
    other: "Other",
};

const AddressTypeBadge = ({ type }: AddressTypeBadgeProps) => {
    return (
        <span className={`sup-badge sup-badge--type sup-badge--address-${type}`}>
            {ADDRESS_TYPE_LABELS[type] ?? type}
        </span>
    );
};

export default AddressTypeBadge;
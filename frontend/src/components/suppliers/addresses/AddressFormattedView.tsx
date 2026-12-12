// frontend/src/components/suppliers/addresses/AddressFormattedView.tsx

import type { SupplierAddress } from "@/types/suppliers";

interface AddressFormattedViewProps {
    address: Pick<SupplierAddress, "line1" | "line2" | "city" | "state" | "postal_code" | "country">;
}

const AddressFormattedView = ({ address }: AddressFormattedViewProps) => {
    const parts = [
        address.line1,
        address.line2,
        address.city,
        address.state,
        address.postal_code,
        address.country
    ].filter(Boolean);

    return (
        <address className="sup-address-formatted">
            {parts.map((part, index) => (
                <span key={index} className="sup-address-formatted__line">{part}</span>
            ))}
        </address>
    );
};

export default AddressFormattedView;
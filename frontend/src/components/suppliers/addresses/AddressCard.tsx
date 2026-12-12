// frontend/src/components/suppliers/addresses/AddressCard.tsx

import type { SupplierAddressListItem } from "@/types/suppliers";
import AddressTypeBadge from "./AddressTypeBadge";
import { LuMapPin, LuStar } from "react-icons/lu";

interface AddressCardProps {
    address: SupplierAddressListItem;
    onClick?: () => void;
}

const AddressCard = ({ address, onClick }: AddressCardProps) => {
    return (
        <div className={`sup-card sup-card--compact ${onClick ? "sup-card--interactive" : ""}`} onClick={onClick}>
            <div className="sup-card__header">
                <div className="sup-card__title-group">
                    <div className="sup-flex-align-center sup-gap-2">
                        <span className="sup-card__title">{address.label || "Address"}</span>
                        {address.is_default && <LuStar size={14} className="sup-text-warning" title="Default Address" />}
                    </div>
                </div>
                <AddressTypeBadge type={address.address_type} />
            </div>

            <div className="sup-card__body">
                <div className="sup-card__row sup-align-start">
                    <LuMapPin size={14} className="sup-text-muted sup-mt-1" />
                    <span>
                        {address.line1}
                        {address.line2 && <><br />{address.line2}</>}
                        <br />
                        {address.city}{address.state ? `, ${address.state}` : ""} {address.postal_code}
                        <br />
                        {address.country}
                    </span>
                </div>
            </div>
        </div>
    );
};

export default AddressCard;
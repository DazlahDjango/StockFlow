// frontend/src/components/suppliers/contacts/ContactCard.tsx

import type { SupplierContactListItem } from "@/types/suppliers";
import ContactRoleBadge from "./ContactRoleBadge";
import { LuMail, LuPhone, LuSmartphone } from "react-icons/lu";

interface ContactCardProps {
    contact: SupplierContactListItem;
    onClick?: () => void;
}

const ContactCard = ({ contact, onClick }: ContactCardProps) => {
    return (
        <div className={`sup-card sup-card--compact ${onClick ? "sup-card--interactive" : ""}`} onClick={onClick}>
            <div className="sup-card__header">
                <div className="sup-card__title-group">
                    <span className="sup-card__title">{contact.name}</span>
                    {contact.title && <span className="sup-card__subtitle">{contact.title}</span>}
                </div>
                <ContactRoleBadge role={contact.role} />
            </div>

            <div className="sup-card__body">
                {contact.email && (
                    <div className="sup-card__row">
                        <LuMail size={14} className="sup-text-muted" />
                        <span>{contact.email}</span>
                    </div>
                )}
                {contact.phone && (
                    <div className="sup-card__row">
                        <LuPhone size={14} className="sup-text-muted" />
                        <span>{contact.phone}</span>
                    </div>
                )}
                {contact.mobile && (
                    <div className="sup-card__row">
                        <LuSmartphone size={14} className="sup-text-muted" />
                        <span>{contact.mobile}</span>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ContactCard;
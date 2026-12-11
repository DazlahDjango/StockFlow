// frontend/src/components/sales/customers/CustomerContactCard.tsx

import { Mail, Phone, User } from "lucide-react";
import { SalesStatusTag } from "../common";
import type { CustomerContactListItem } from "@/types/sales";

interface CustomerContactCardProps {
    contact: CustomerContactListItem;
    onEdit?: (id: string) => void;
}

export const CustomerContactCard = ({ contact, onEdit }: CustomerContactCardProps) => {
    return (
        <div className="sls-card sls-contact-card">
            <div className="sls-card-header">
                <div className="sls-flex sls-items-center sls-gap-2">
                    <User size={16} className="sls-icon-muted" />
                    <h4 className="sls-font-medium">{contact.first_name} {contact.last_name}</h4>
                </div>
                {contact.is_primary && <SalesStatusTag descriptor={{ label: "Primary", tone: "success" }} size="sm" />}
            </div>
            <div className="sls-card-body">
                <div className="sls-card-row"><Mail size={14} className="sls-icon-muted" /><span>{contact.email || "—"}</span></div>
                <div className="sls-card-row"><Phone size={14} className="sls-icon-muted" /><span>{contact.phone || contact.mobile || "—"}</span></div>
            </div>
            {onEdit && (
                <div className="sls-card-footer sls-justify-end">
                    <button className="sls-btn-text" onClick={() => onEdit(contact.id)}>Edit Contact</button>
                </div>
            )}
        </div>
    );
};

export default CustomerContactCard;
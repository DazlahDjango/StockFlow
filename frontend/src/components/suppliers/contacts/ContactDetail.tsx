// frontend/src/components/suppliers/contacts/ContactDetail.tsx

import type { SupplierContact } from "@/types/suppliers";
import ContactRoleBadge from "./ContactRoleBadge";
import { LuMail, LuPhone, LuSmartphone, LuBuilding2, LuCalendar } from "react-icons/lu";
import { formatSupplierDate } from "@/utils/suppliers";

interface ContactDetailProps {
    contact: SupplierContact;
    children?: React.ReactNode;
}

const ContactDetail = ({ contact, children }: ContactDetailProps) => {
    return (
        <div className="sup-detail-panel">
            <div className="sup-detail-panel__header">
                <div>
                    <h2 className="sup-detail-panel__title">{contact.name}</h2>
                    <p className="sup-detail-panel__subtitle">{contact.title || "No title specified"}</p>
                </div>
                <ContactRoleBadge role={contact.role} />
            </div>

            <div className="sup-detail-panel__body">
                <ul className="sup-list-group">
                    <li className="sup-list-item">
                        <LuMail size={16} className="sup-text-muted" />
                        <span>{contact.email || "N/A"}</span>
                    </li>
                    <li className="sup-list-item">
                        <LuPhone size={16} className="sup-text-muted" />
                        <span>{contact.phone || "N/A"}</span>
                    </li>
                    <li className="sup-list-item">
                        <LuSmartphone size={16} className="sup-text-muted" />
                        <span>{contact.mobile || "N/A"}</span>
                    </li>
                    <li className="sup-list-item">
                        <LuBuilding2 size={16} className="sup-text-muted" />
                        <span>{contact.department || "No department"}</span>
                    </li>
                    <li className="sup-list-item">
                        <LuCalendar size={16} className="sup-text-muted" />
                        <span>Added on {formatSupplierDate(contact.created_at)}</span>
                    </li>
                </ul>

                {contact.notes && (
                    <div className="sup-mt-4">
                        <h4 className="sup-text-sm sup-text-muted sup-mb-2">Notes</h4>
                        <p className="sup-detail-panel__notes">{contact.notes}</p>
                    </div>
                )}

                {children && <div className="sup-mt-4">{children}</div>}
            </div>
        </div>
    );
};

export default ContactDetail;
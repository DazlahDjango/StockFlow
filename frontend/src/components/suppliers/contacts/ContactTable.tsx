// frontend/src/components/suppliers/contacts/ContactTable.tsx

import type { SupplierContactListItem } from "@/types/suppliers";
import ContactRoleBadge from "./ContactRoleBadge";
import { LuPencil, LuTrash2, LuStar } from "react-icons/lu";

interface ContactTableProps {
    contacts: SupplierContactListItem[];
    onEdit?: (contact: SupplierContactListItem) => void;
    onDelete?: (contact: SupplierContactListItem) => void;
    onSetPrimary?: (contact: SupplierContactListItem) => void;
}

const ContactTable = ({ contacts, onEdit, onDelete, onSetPrimary }: ContactTableProps) => {
    return (
        <div className="sup-table-wrapper">
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Role</th>
                        <th>Email</th>
                        <th>Phone</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {contacts.map((contact) => (
                        <tr key={contact.id}>
                            <td>
                                <div className="sup-table__identity">
                                    <div className="sup-flex-align-center sup-gap-2">
                                        <span className="sup-table__name">{contact.name}</span>
                                        {contact.is_primary && <LuStar size={14} className="sup-text-warning" title="Primary Contact" />}
                                    </div>
                                    {contact.title && <span className="sup-text-muted sup-text-sm">{contact.title}</span>}
                                </div>
                            </td>
                            <td><ContactRoleBadge role={contact.role} /></td>
                            <td className="sup-text-muted">{contact.email || "N/A"}</td>
                            <td className="sup-text-muted">{contact.phone || contact.mobile || "N/A"}</td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    {!contact.is_primary && onSetPrimary && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onSetPrimary(contact)} title="Set as Primary">
                                            <LuStar size={16} />
                                        </button>
                                    )}
                                    {onEdit && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onEdit(contact)} title="Edit">
                                            <LuPencil size={16} />
                                        </button>
                                    )}
                                    {onDelete && (
                                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={() => onDelete(contact)} title="Delete">
                                            <LuTrash2 size={16} />
                                        </button>
                                    )}
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ContactTable;
// frontend/src/components/suppliers/contacts/ContactList.tsx

import type { SupplierContactListItem } from "@/types/suppliers";
import ContactCard from "./ContactCard";
import ContactTable from "./ContactTable";
import { SupplierEmptyState, SupplierLoadingSkeleton } from "../common";
import { LuUsers } from "react-icons/lu";

interface ContactListProps {
    contacts: SupplierContactListItem[];
    viewMode?: "table" | "grid";
    loading?: boolean;
    onEdit?: (contact: SupplierContactListItem) => void;
    onDelete?: (contact: SupplierContactListItem) => void;
    onSetPrimary?: (contact: SupplierContactListItem) => void;
    onCreateClick?: () => void;
}

const ContactList = ({
    contacts,
    viewMode = "table",
    loading = false,
    onEdit,
    onDelete,
    onSetPrimary,
    onCreateClick
}: ContactListProps) => {
    if (loading) {
        return <SupplierLoadingSkeleton type={viewMode === "table" ? "table" : "card"} rows={3} />;
    }

    if (contacts.length === 0) {
        return (
            <SupplierEmptyState
                icon={<LuUsers size={32} />}
                title="No contacts found"
                description="Add contacts to this supplier to keep track of key personnel."
                action={
                    <button type="button" className="sup-btn sup-btn--primary" onClick={onCreateClick}>
                        Add Contact
                    </button>
                }
            />
        );
    }

    return (
        <div className="sup-list">
            {viewMode === "table" ? (
                <ContactTable contacts={contacts} onEdit={onEdit} onDelete={onDelete} onSetPrimary={onSetPrimary} />
            ) : (
                <div className="sup-grid">
                    {contacts.map((contact) => (
                        <ContactCard key={contact.id} contact={contact} />
                    ))}
                </div>
            )}
        </div>
    );
};

export default ContactList;
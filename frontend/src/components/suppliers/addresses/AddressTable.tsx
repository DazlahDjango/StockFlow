// frontend/src/components/suppliers/addresses/AddressTable.tsx

import type { SupplierAddressListItem } from "@/types/suppliers";
import AddressTypeBadge from "./AddressTypeBadge";
import { LuPencil, LuTrash2, LuStar } from "react-icons/lu";

interface AddressTableProps {
    addresses: SupplierAddressListItem[];
    onEdit?: (address: SupplierAddressListItem) => void;
    onDelete?: (address: SupplierAddressListItem) => void;
    onSetDefault?: (address: SupplierAddressListItem) => void;
}

const AddressTable = ({ addresses, onEdit, onDelete, onSetDefault }: AddressTableProps) => {
    return (
        <div className="sup-table-wrapper">
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Label</th>
                        <th>Type</th>
                        <th>Address</th>
                        <th>Country</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {addresses.map((address) => (
                        <tr key={address.id}>
                            <td>
                                <div className="sup-flex-align-center sup-gap-2">
                                    <span className="sup-table__name">{address.label || "Address"}</span>
                                    {address.is_default && <LuStar size={14} className="sup-text-warning" title="Default" />}
                                </div>
                            </td>
                            <td><AddressTypeBadge type={address.address_type} /></td>
                            <td>
                                <div className="sup-text-sm sup-text-secondary">
                                    {address.line1}<br />
                                    {address.city}{address.state ? `, ${address.state}` : ""}
                                </div>
                            </td>
                            <td className="sup-text-muted">{address.country}</td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    {!address.is_default && onSetDefault && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onSetDefault(address)} title="Set Default">
                                            <LuStar size={16} />
                                        </button>
                                    )}
                                    {onEdit && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onEdit(address)} title="Edit">
                                            <LuPencil size={16} />
                                        </button>
                                    )}
                                    {onDelete && (
                                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={() => onDelete(address)} title="Delete">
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

export default AddressTable;
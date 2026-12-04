import React from "react";
import type { Permission } from "@/types/accounts";

interface RolePermissionsPickerProps {
    permissions: Permission[];
    selectedCodes: string[];
    onChange: (selectedCodes: string[]) => void;
}

const RolePermissionsPicker: React.FC<RolePermissionsPickerProps> = ({ permissions, selectedCodes, onChange }) => {
    // Group permissions by resource
    const grouped = permissions.reduce<Record<string, Permission[]>>((acc, perm) => {
        if (!acc[perm.resource]) acc[perm.resource] = [];
        acc[perm.resource]!.push(perm);
        return acc;
    }, {});

    const togglePermission = (code: string) => {
        if (selectedCodes.includes(code)) {
            onChange(selectedCodes.filter((c) => c !== code));
        } else {
            onChange([...selectedCodes, code]);
        }
    };

    const toggleResource = (resource: string, checked: boolean) => {
        const resourceCodes = grouped[resource]?.map(p => p.code) || [];
        if (checked) {
            onChange(Array.from(new Set([...selectedCodes, ...resourceCodes])));
        } else {
            onChange(selectedCodes.filter(c => !resourceCodes.includes(c)));
        }
    };

    return (
        <div className="acc-permissions-picker">
            {Object.entries(grouped).map(([resource, perms]) => {
                const allSelected = perms.every(p => selectedCodes.includes(p.code));
                return (
                    <div key={resource} className="acc-permission-group">
                        <div className="acc-permission-group-header">
                            <label className="acc-checkbox-label font-medium">
                                <input
                                    type="checkbox"
                                    className="acc-checkbox"
                                    checked={allSelected}
                                    onChange={(e) => toggleResource(resource, e.target.checked)}
                                />
                                {resource.charAt(0).toUpperCase() + resource.slice(1).replace(/_/g, " ")}
                            </label>
                        </div>
                        <div className="acc-permission-group-body">
                            {perms.map(perm => (
                                <label key={perm.code} className="acc-checkbox-label acc-permission-item">
                                    <input
                                        type="checkbox"
                                        className="acc-checkbox"
                                        checked={selectedCodes.includes(perm.code)}
                                        onChange={() => togglePermission(perm.code)}
                                    />
                                    <span>{perm.name}</span>
                                </label>
                            ))}
                        </div>
                    </div>
                );
            })}
        </div>
    );
};

export default RolePermissionsPicker;
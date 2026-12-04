import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { usePermissions } from "@/hooks/accounts";
import { useRoles } from "@/hooks/accounts";
import { PermissionList, PermissionDetailPanel } from "@/components/accounts/permissions";
import type { Permission } from "@/types/accounts";

const PermissionsPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const { permissions, loading, listPermissions } = usePermissions();
    const { roles } = useRoles();

    const [selectedPermission, setSelectedPermission] = useState<Permission | null>(null);
    const [search, setSearch] = useState("");
    const [resourceFilter, setResourceFilter] = useState("");

    useEffect(() => {
        listPermissions(tenantSlug);
    }, [tenantSlug, listPermissions]);

    const filteredPermissions = permissions.filter((p) => {
        const matchesSearch = p.name.toLowerCase().includes(search.toLowerCase()) || p.code.toLowerCase().includes(search.toLowerCase());
        const matchesResource = resourceFilter ? p.resource === resourceFilter : true;
        return matchesSearch && matchesResource;
    });

    const availableResources = Array.from(new Set(permissions.map((p) => p.resource))).sort();

    // Find roles that have the selected permission
    const rolesWithPermission = selectedPermission
        ? roles.filter((r) => r.permissions.some((p) => p.code === selectedPermission.code))
        : [];

    return (
        <div className="acc-page-container">
            <div className="acc-page-header">
                <div>
                    <h1 className="acc-page-title">System Permissions</h1>
                    <p className="acc-page-subtitle">View and understand the available permissions in StockFlow.</p>
                </div>
            </div>

            <PermissionList
                permissions={filteredPermissions}
                loading={loading}
                onRowClick={setSelectedPermission}
                search={search}
                onSearchChange={setSearch}
                resourceFilter={resourceFilter}
                onResourceFilterChange={setResourceFilter}
                availableResources={availableResources}
                onClearFilters={() => { setSearch(""); setResourceFilter(""); }}
            />

            <PermissionDetailPanel
                permission={selectedPermission}
                rolesWithPermission={rolesWithPermission}
                onClose={() => setSelectedPermission(null)}
            />
        </div>
    );
};

export default PermissionsPage;
// frontend/src/pages/suppliers/ImportExportPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierImportExport } from "@/hooks/suppliers";
import { ExportDialog, ImportDialog } from "@/components/suppliers/importExport";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import { downloadSupplierExport } from "@/utils/suppliers";
import { LuDownload, LuUpload } from "react-icons/lu";

const ImportExportPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { exportSuppliers, importSuppliers } = useSupplierImportExport(tenantSlug);

    const [isExportOpen, setIsExportOpen] = useState(false);
    const [isImportOpen, setIsImportOpen] = useState(false);
    const [isExporting, setIsExporting] = useState(false);

    const handleExport = async (payload: any) => {
        setIsExporting(true);
        try {
            const result = await exportSuppliers(payload);
            downloadSupplierExport(result.content, result.format);
            setIsExportOpen(false);
        } finally {
            setIsExporting(false);
        }
    };

    return (
        <div className="sup-page sup-page--narrow">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Import / Export" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Data Management</h1>
            </div>

            <div className="sup-grid">
                <div className="sup-panel sup-flex-column sup-align-center sup-gap-4 sup-p-6">
                    <div className="sup-empty__icon"><LuDownload size={32} /></div>
                    <h3 className="sup-text-lg sup-font-medium">Export Suppliers</h3>
                    <p className="sup-text-sm sup-text-muted sup-text-center">Download a copy of all your supplier data in CSV or JSON format.</p>
                    <button className="sup-btn sup-btn--secondary" onClick={() => setIsExportOpen(true)}>
                        Export Data
                    </button>
                </div>

                <div className="sup-panel sup-flex-column sup-align-center sup-gap-4 sup-p-6">
                    <div className="sup-empty__icon"><LuUpload size={32} /></div>
                    <h3 className="sup-text-lg sup-font-medium">Import Suppliers</h3>
                    <p className="sup-text-sm sup-text-muted sup-text-center">Bulk upload suppliers from a CSV or JSON file. Preview before saving.</p>
                    <button className="sup-btn sup-btn--secondary" onClick={() => setIsImportOpen(true)}>
                        Import Data
                    </button>
                </div>
            </div>

            <ExportDialog
                isOpen={isExportOpen}
                onClose={() => setIsExportOpen(false)}
                onExport={handleExport}
                isExporting={isExporting}
            />

            <ImportDialog
                isOpen={isImportOpen}
                onClose={() => setIsImportOpen(false)}
                onImport={importSuppliers}
            />
        </div>
    );
};

export default ImportExportPage;
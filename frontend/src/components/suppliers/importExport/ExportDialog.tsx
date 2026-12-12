// frontend/src/components/suppliers/importExport/ExportDialog.tsx

import { useState } from "react";
import type { SupplierExportFormat, SupplierExportRequest } from "@/types/suppliers";
import ExportFormatPicker from "./ExportFormatPicker";
import { LuDownload, LuX, LuLoader } from "react-icons/lu";

interface ExportDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onExport: (payload: SupplierExportRequest) => Promise<void>;
    isExporting?: boolean;
}

const ExportDialog = ({ isOpen, onClose, onExport, isExporting }: ExportDialogProps) => {
    const [format, setFormat] = useState<SupplierExportFormat>("csv");

    if (!isOpen) return null;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onExport({ format });
    };

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Export Suppliers</h3>
                <p className="sup-dialog__desc">Choose the format you want to download your supplier data in.</p>

                <form className="sup-form" onSubmit={handleSubmit}>
                    <ExportFormatPicker selected={format} onChange={setFormat} />

                    <div className="sup-dialog__actions">
                        <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose} disabled={isExporting}>
                            <LuX size={16} /> Cancel
                        </button>
                        <button type="submit" className="sup-btn sup-btn--primary" disabled={isExporting}>
                            {isExporting ? <LuLoader className="sup-spin" size={16} /> : <LuDownload size={16} />}
                            {isExporting ? "Exporting..." : "Download Export"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default ExportDialog;
// frontend/src/components/suppliers/importExport/ImportDialog.tsx

import { useState, useRef } from "react";
import type { SupplierExportFormat, SupplierImportRequest, SupplierImportResponse } from "@/types/suppliers";
import ImportPreviewTable from "./ImportPreviewTable";
import ImportResultSummary from "./ImportResultSummary";
import { parseCsvContent } from "@/utils/suppliers";
import { LuUpload, LuX, LuLoader, LuFile, LuArrowLeft } from "react-icons/lu";

interface ImportDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onImport: (payload: SupplierImportRequest) => Promise<SupplierImportResponse>;
    isImporting?: boolean;
}

const ImportDialog = ({ isOpen, onClose, onImport, isImporting }: ImportDialogProps) => {
    const [file, setFile] = useState<File | null>(null);
    const [fileContent, setFileContent] = useState<string | null>(null);
    const [previewRows, setPreviewRows] = useState<Record<string, string>[]>([]);
    const [result, setResult] = useState<SupplierImportResponse | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    if (!isOpen) return null;

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const selected = e.target.files?.[0];
        if (!selected) return;

        setFile(selected);
        const reader = new FileReader();
        reader.onload = (event) => {
            const content = event.target?.result as string;
            setFileContent(content);
            if (selected.name.endsWith(".csv")) {
                setPreviewRows(parseCsvContent(content));
            }
        };
        reader.readAsText(selected);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!file || !fileContent) return;

        const format: SupplierExportFormat = file.name.endsWith(".json") ? "json" : "csv";
        const res = await onImport({ format, content: fileContent });
        setResult(res);
    };

    const reset = () => {
        setFile(null);
        setFileContent(null);
        setPreviewRows([]);
        setResult(null);
    };

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog sup-dialog--lg">
                <div className="sup-dialog__header">
                    <h3 className="sup-dialog__title">Import Suppliers</h3>
                    <button type="button" className="sup-icon-btn" onClick={onClose}>
                        <LuX size={20} />
                    </button>
                </div>

                {result ? (
                    <div className="sup-mt-4">
                        <ImportResultSummary result={result} />
                        <div className="sup-dialog__actions sup-mt-6">
                            <button type="button" className="sup-btn sup-btn--secondary" onClick={reset}>
                                <LuArrowLeft size={16} /> Import Another File
                            </button>
                            <button type="button" className="sup-btn sup-btn--primary" onClick={onClose}>
                                Done
                            </button>
                        </div>
                    </div>
                ) : (
                    <form className="sup-form" onSubmit={handleSubmit}>
                        {!file ? (
                            <div className="sup-file-upload" onClick={() => fileInputRef.current?.click()}>
                                <input
                                    type="file"
                                    accept=".csv, .json"
                                    ref={fileInputRef}
                                    className="sup-hidden"
                                    onChange={handleFileChange}
                                />
                                <div className="sup-flex-column-align-center sup-text-muted">
                                    <LuUpload size={32} className="sup-mb-2" />
                                    <span className="sup-font-medium">Click to browse or drag and drop</span>
                                    <span className="sup-text-sm sup-mt-1">Accepted formats: .csv, .json</span>
                                </div>
                            </div>
                        ) : (
                            <div className="sup-import-file-selected">
                                <div className="sup-flex-align-center sup-gap-2">
                                    <LuFile size={20} className="sup-text-primary" />
                                    <div className="sup-flex-column">
                                        <span className="sup-font-medium">{file.name}</span>
                                        <span className="sup-text-xs sup-text-muted">{(file.size / 1024).toFixed(1)} KB</span>
                                    </div>
                                </div>
                                <button type="button" className="sup-btn sup-btn--ghost sup-btn--sm" onClick={reset}>
                                    Change File
                                </button>
                            </div>
                        )}

                        {previewRows.length > 0 && (
                            <div className="sup-mt-4">
                                <h4 className="sup-text-sm sup-font-medium sup-mb-2">Data Preview</h4>
                                <ImportPreviewTable rows={previewRows} />
                            </div>
                        )}

                        <div className="sup-dialog__actions sup-mt-6">
                            <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose} disabled={isImporting}>
                                Cancel
                            </button>
                            <button type="submit" className="sup-btn sup-btn--primary" disabled={!file || !fileContent || isImporting}>
                                {isImporting ? <LuLoader className="sup-spin" size={16} /> : <LuUpload size={16} />}
                                {isImporting ? "Importing..." : "Start Import"}
                            </button>
                        </div>
                    </form>
                )}
            </div>
        </div>
    );
};

export default ImportDialog;
// frontend/src/components/reporting/common/ExportButton.tsx

import { useState } from "react";
import { Download, Loader } from "lucide-react";
import { useExports } from "@/hooks/reporting/useExports";
import { useReportExport } from "@/hooks/reporting/useReportExport";
import type { ExportFormat } from "@/constants/api/reporting";

export interface ExportButtonProps {
    slug: string;
    reportKey: string;
    params?: Record<string, unknown>;
    label?: string;
    defaultFormat?: ExportFormat;
    className?: string;
}

const ExportButton = ({ slug, reportKey, params, label = "Export", defaultFormat = "csv", className = "" }: ExportButtonProps) => {
    const { creating, exportNow } = useReportExport({ slug });
    const { loadJobs } = useExports({ slug });
    const [format, setFormat] = useState<ExportFormat>(defaultFormat);

    const handleClick = async () => {
        try {
            await exportNow(reportKey, format, params);
            await loadJobs();
        } catch {
            return;
        }
    };

    return (
        <div className={`rpt-export-button ${className}`.trim()}>
            <select
                className="rpt-export-button__format"
                value={format}
                onChange={(e) => setFormat(e.target.value as ExportFormat)}
                aria-label="Export format"
            >
                <option value="csv">CSV</option>
                <option value="xlsx">XLSX</option>
                <option value="pdf">PDF</option>
            </select>
            <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={handleClick} disabled={creating}>
                {creating ? <Loader size={14} className="rpt-spin" /> : <Download size={14} />}
                <span>{creating ? "Exporting…" : label}</span>
            </button>
        </div>
    );
};

export default ExportButton;
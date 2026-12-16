// frontend/src/components/reporting/exports/ExportFormatPicker.tsx

import { FileSpreadsheet, FileText, File } from "lucide-react";
import { EXPORT_FORMATS, EXPORT_FORMAT_LABELS } from "@/constants/api/reporting";
import type { ExportFormat } from "@/constants/api/reporting";

export interface ExportFormatPickerProps {
    value: ExportFormat;
    onChange: (format: ExportFormat) => void;
    className?: string;
}

const FORMAT_ICONS: Record<ExportFormat, React.ReactNode> = {
    csv: <File size={16} />,
    xlsx: <FileSpreadsheet size={16} />,
    pdf: <FileText size={16} />,
};

const ExportFormatPicker = ({ value, onChange, className = "" }: ExportFormatPickerProps) => (
    <div className={`rpt-export-format-picker ${className}`.trim()} role="radiogroup" aria-label="Export format">
        {EXPORT_FORMATS.map((format) => (
            <button
                key={format}
                type="button"
                role="radio"
                aria-checked={value === format}
                className={`rpt-export-format ${value === format ? "rpt-export-format--active" : ""}`.trim()}
                onClick={() => onChange(format)}
            >
                <span className="rpt-export-format__icon">{FORMAT_ICONS[format]}</span>
                <span className="rpt-export-format__label">{EXPORT_FORMAT_LABELS[format]}</span>
            </button>
        ))}
    </div>
);

export default ExportFormatPicker;
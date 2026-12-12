// frontend/src/components/suppliers/importExport/ExportFormatPicker.tsx

import type { SupplierExportFormat } from "@/types/suppliers";
import { LuFileJson, LuFileSpreadsheet } from "react-icons/lu";

interface ExportFormatPickerProps {
    selected: SupplierExportFormat;
    onChange: (format: SupplierExportFormat) => void;
}

const ExportFormatPicker = ({ selected, onChange }: ExportFormatPickerProps) => {
    return (
        <div className="sup-format-picker">
            <button
                type="button"
                className={`sup-format-option ${selected === "csv" ? "sup-format-option--selected" : ""}`}
                onClick={() => onChange("csv")}
            >
                <div className="sup-format-option__icon">
                    <LuFileSpreadsheet size={24} />
                </div>
                <div className="sup-format-option__info">
                    <span className="sup-format-option__title">CSV</span>
                    <span className="sup-format-option__desc">Best for Excel and spreadsheets</span>
                </div>
            </button>

            <button
                type="button"
                className={`sup-format-option ${selected === "json" ? "sup-format-option--selected" : ""}`}
                onClick={() => onChange("json")}
            >
                <div className="sup-format-option__icon">
                    <LuFileJson size={24} />
                </div>
                <div className="sup-format-option__info">
                    <span className="sup-format-option__title">JSON</span>
                    <span className="sup-format-option__desc">Best for developers and API integrations</span>
                </div>
            </button>
        </div>
    );
};

export default ExportFormatPicker;
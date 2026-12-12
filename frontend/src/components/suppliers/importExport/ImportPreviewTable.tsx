// frontend/src/components/suppliers/importExport/ImportPreviewTable.tsx

interface ImportPreviewTableProps {
    rows: Record<string, string>[];
    maxRows?: number;
}

const ImportPreviewTable = ({ rows, maxRows = 5 }: ImportPreviewTableProps) => {
    if (rows.length === 0) return null;

    const displayRows = rows.slice(0, maxRows);
    const firstRow = displayRows[0];

    if (!firstRow) return null; // <-- Added guard to satisfy TypeScript

    const headers = Object.keys(firstRow);

    return (
        <div className="sup-table-wrapper sup-mt-4">
            <div className="sup-import-preview-header">
                <span className="sup-text-sm sup-text-muted">Previewing first {displayRows.length} rows</span>
            </div>
            <table className="sup-table">
                <thead>
                    <tr>
                        {headers.map(h => <th key={h}>{h}</th>)}
                    </tr>
                </thead>
                <tbody>
                    {displayRows.map((row, i) => (
                        <tr key={i}>
                            {headers.map(h => <td key={h}>{row[h]}</td>)}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ImportPreviewTable;
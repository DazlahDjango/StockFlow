// frontend/src/components/catalog/images/ProductImageUploader.tsx

import { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";

export interface ProductImageUploaderProps {
    onFilesSelected: (files: File[]) => void;
    isUploading: boolean;
}

export const ProductImageUploader = ({ onFilesSelected, isUploading }: ProductImageUploaderProps) => {
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [isDragOver, setIsDragOver] = useState(false);

    const handleDragOver = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragOver(true);
    };

    const handleDragLeave = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragOver(false);
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragOver(false);
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            onFilesSelected(Array.from(e.dataTransfer.files));
        }
    };

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files.length > 0) {
            onFilesSelected(Array.from(e.target.files));
        }
        // reset input
        if (fileInputRef.current) fileInputRef.current.value = "";
    };

    return (
        <div
            className={`cat-uploader-zone ${isDragOver ? "cat-uploader-drag" : ""} ${isUploading ? "cat-uploader-disabled" : ""}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => !isUploading && fileInputRef.current?.click()}
        >
            <input
                type="file"
                multiple
                accept="image/*"
                className="cat-hidden"
                ref={fileInputRef}
                onChange={handleFileChange}
                disabled={isUploading}
            />
            <UploadCloud size={32} className="cat-text-muted cat-mb-2" />
            <p className="cat-text-primary">{isUploading ? "Uploading..." : "Click or drag images here to upload"}</p>
            <p className="cat-text-muted cat-text-sm">Supports JPG, PNG, WEBP</p>
        </div>
    );
};

export default ProductImageUploader;
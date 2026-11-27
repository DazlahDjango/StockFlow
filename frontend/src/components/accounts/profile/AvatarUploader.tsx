import React, { useRef, useState } from "react";
import { LuUpload, LuLoader, LuUser } from "react-icons/lu";
import type { User } from "@/types/accounts";

interface AvatarUploaderProps {
    user: User;
    onUpload: (file: File) => Promise<void>;
    onRemove: () => void;
    isUploading?: boolean;
}

const AvatarUploader: React.FC<AvatarUploaderProps> = ({ user, onUpload, onRemove, isUploading }) => {
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [error, setError] = useState<string | null>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        // Basic validation (2MB limit, images only)
        if (file.size > 2 * 1024 * 1024) {
            setError("File size must be less than 2MB");
            return;
        }
        if (!file.type.startsWith("image/")) {
            setError("File must be an image");
            return;
        }

        setError(null);
        onUpload(file);
        if (fileInputRef.current) fileInputRef.current.value = "";
    };

    return (
        <div className="acc-avatar-uploader">
            <div className="acc-avatar-preview">
                {user.avatar ? (
                    <img src={user.avatar} alt="Profile" className="acc-avatar-image" />
                ) : (
                    <div className="acc-avatar-placeholder">
                        <LuUser size={48} className="acc-text-muted" />
                    </div>
                )}
            </div>

            <div className="acc-avatar-actions">
                <input
                    type="file"
                    accept="image/*"
                    ref={fileInputRef}
                    onChange={handleFileChange}
                    className="hidden"
                    id="avatar-upload"
                />
                <label htmlFor="avatar-upload" className={`acc-btn-secondary ${isUploading ? "opacity-50 pointer-events-none" : ""}`}>
                    {isUploading ? <><LuLoader className="acc-spin" /> Uploading...</> : <><LuUpload size={16} /> Upload New</>}
                </label>

                {user.avatar && (
                    <button className="acc-btn-danger acc-btn-sm" onClick={onRemove} type="button">
                        Remove
                    </button>
                )}
            </div>
            {error && <span className="acc-error-text">{error}</span>}
        </div>
    );
};

export default AvatarUploader;
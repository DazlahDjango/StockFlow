// frontend/src/components/suppliers/common/SupplierAvatar.tsx

import { supplierInitials } from "@/utils/suppliers";

interface SupplierAvatarProps {
    name: string;
    size?: "sm" | "md" | "lg";
    className?: string;
}

const SupplierAvatar = ({ name, size = "md", className = "" }: SupplierAvatarProps) => {
    const initials = supplierInitials(name);

    const colors = ["#f87171", "#fb923c", "#fbbf24", "#a3e635", "#34d399", "#22d3ee", "#818cf8", "#c084fc", "#f472b6"];
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
        hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    const colorIndex = Math.abs(hash) % colors.length;
    const backgroundColor = colors[colorIndex];

    return (
        <div
            className={`sup-avatar sup-avatar--${size} ${className}`.trim()}
            style={{ backgroundColor }}
            title={name}
            aria-label={`Avatar for ${name}`}
        >
            {initials}
        </div>
    );
};

export default SupplierAvatar;
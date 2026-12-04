import { ChevronRight, MapPin } from "lucide-react";

interface LocationPathBreadcrumbsProps {
    path: string;
}

export const LocationPathBreadcrumbs = ({ path }: LocationPathBreadcrumbsProps) => {
    if (!path) return null;

    const parts = path.split("/");

    return (
        <div className="war-breadcrumbs">
            <MapPin size={14} className="war-breadcrumb-icon" />
            {parts.map((part, index) => (
                <span key={index} className="war-breadcrumb-item">
                    {index > 0 && <ChevronRight size={12} className="war-breadcrumb-sep" />}
                    <span className="war-breadcrumb-text">{part}</span>
                </span>
            ))}
        </div>
    );
};

export default LocationPathBreadcrumbs;
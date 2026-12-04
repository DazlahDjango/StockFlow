import { MapPin, Boxes, MoreVertical } from "lucide-react";
import { Link } from "react-router-dom";
import type { Location } from "@/types/warehouse";
import LocationStatusBadge from "../common/LocationStatusBadge";

interface LocationCardProps {
    location: Location;
    onEdit: (loc: Location) => void;
}

export const LocationCard = ({ location, onEdit }: LocationCardProps) => {
    return (
        <div className="war-card">
            <div className="war-card-header">
                <div className="war-card-icon-wrap">
                    <MapPin size={20} className="war-text-primary" />
                </div>
                <div className="war-card-title-group">
                    <Link to={`./${location.id}`} className="war-card-title">{location.name}</Link>
                    <span className="war-card-subtitle">{location.code}</span>
                </div>
                <div className="war-card-actions">
                    <button className="war-icon-btn" onClick={() => onEdit(location)}><MoreVertical size={16} /></button>
                </div>
            </div>
            <div className="war-card-body">
                <div className="war-card-row">
                    <Boxes size={14} className="war-text-muted" />
                    <span className="war-text-secondary capitalize">{location.location_type}</span>
                </div>
            </div>
            <div className="war-card-footer">
                <LocationStatusBadge status={location.status} />
            </div>
        </div>
    );
};

export default LocationCard;
import { useState } from "react";
import { ChevronRight, ChevronDown, MapPin } from "lucide-react";
import { Link } from "react-router-dom";
import type { LocationTreeNode } from "@/utils/warehouse/hierarchy.util";
import LocationStatusBadge from "../common/LocationStatusBadge";

interface LocationTreeProps {
    nodes: LocationTreeNode[];
    warehouseId: number | string;
    onEdit: (loc: any) => void;
    onDelete: (loc: any) => void;
    onMove: (loc: any) => void;
    onSetDefault: (loc: any) => void;
}

const TreeNode = ({ node, warehouseId, onEdit, onDelete, onMove, onSetDefault, level = 0 }: { node: LocationTreeNode, warehouseId: number | string, level?: number } & Omit<LocationTreeProps, "nodes">) => {
    const [expanded, setExpanded] = useState(true);
    const hasChildren = node.children && node.children.length > 0;

    return (
        <div className="war-tree-node">
            <div className="war-tree-row" style={{ paddingLeft: `${level * 24 + 12}px` }}>
                <div className="war-tree-expander" onClick={() => setExpanded(!expanded)}>
                    {hasChildren ? (
                        expanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />
                    ) : (
                        <span className="war-tree-spacer" />
                    )}
                </div>
                <div className="war-tree-icon"><MapPin size={16} className="war-text-muted" /></div>
                <div className="war-tree-content">
                    <Link to={`./${node.id}`} className="war-tree-title">{node.name}</Link>
                    <span className="war-tree-code">{node.code}</span>
                </div>
                <div className="war-tree-status">
                    <LocationStatusBadge status={node.status} />
                </div>
                <div className="war-tree-actions">
                    <button className="war-icon-btn" onClick={() => onSetDefault(node)} title="Set as Default"><MapPin size={16} /></button>
                    <button className="war-icon-btn" onClick={() => onMove(node)} title="Move Location"><ChevronRight size={16} /></button>
                    <button className="war-icon-btn" onClick={() => onEdit(node)}>Edit</button>
                    <button className="war-icon-btn war-text-danger" onClick={() => onDelete(node)}>Delete</button>
                </div>
            </div>
            {expanded && hasChildren && (
                <div className="war-tree-children">
                    {node.children.map(child => (
                        <TreeNode key={child.id} node={child} warehouseId={warehouseId} level={level + 1} onEdit={onEdit} onDelete={onDelete} onMove={onMove} onSetDefault={onSetDefault} />
                    ))}
                </div>
            )}
        </div>
    );
};

export const LocationTree = ({ nodes, warehouseId, onEdit, onDelete, onMove, onSetDefault }: LocationTreeProps) => {
    return (
        <div className="war-tree">
            {nodes.map(node => (
                <TreeNode key={node.id} node={node} warehouseId={warehouseId} onEdit={onEdit} onDelete={onDelete} onMove={onMove} onSetDefault={onSetDefault} />
            ))}
        </div>
    );
};

export default LocationTree;
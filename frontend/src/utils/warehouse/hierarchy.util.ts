import type { Location, LocationTreeResponse } from "../../types/warehouse";

export interface LocationTreeNode extends LocationTreeResponse {
    children: LocationTreeNode[];
}

export const buildLocationTree = (flatLocations: LocationTreeResponse[]): LocationTreeNode[] => {
    const map: Record<number, LocationTreeNode> = {};
    const roots: LocationTreeNode[] = [];

    flatLocations.forEach(loc => { map[loc.id] = { ...loc, children: [] }; });

    flatLocations.forEach(loc => {
        const node = map[loc.id];
        if (loc.parent_id !== null && map[loc.parent_id]) {
            map[loc.parent_id].children.push(node);
        } else {
            roots.push(node);
        }
    });

    const sortNodes = (nodes: LocationTreeNode[]) => {
        nodes.sort((a, b) => a.sort_order - b.sort_order || a.code.localeCompare(b.code));
        nodes.forEach(n => sortNodes(n.children));
    };
    sortNodes(roots);

    return roots;
};

export const flattenLocationTree = (tree: LocationTreeNode[]): LocationTreeNode[] => {
    let flat: LocationTreeNode[] = [];
    tree.forEach(node => {
        flat.push(node);
        if (node.children.length > 0) flat = flat.concat(flattenLocationTree(node.children));
    });
    return flat;
};

export const parseLocationPath = (path: string): string[] => {
    if (!path) return [];
    return path.split("/");
};

export const getLocationBreadcrumbs = (path: string, allLocations: Location[]): Location[] => {
    const codes = parseLocationPath(path);
    const result: Location[] = [];
    let currentPath = "";

    codes.forEach(code => {
        currentPath = currentPath ? `${currentPath}/${code}` : code;
        const loc = allLocations.find(l => l.path === currentPath);
        if (loc) result.push(loc);
    });

    return result;
};

export const getLocationDepth = (path: string): number => {
    if (!path) return 0;
    return parseLocationPath(path).length - 1;
};
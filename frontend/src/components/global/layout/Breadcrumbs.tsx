import React from "react";
import { Link, useLocation } from "react-router-dom";
import { LuChevronRight } from "react-icons/lu";

interface BreadcrumbsProps {
    homeLabel?: string;
    homePath?: string;
}

export const Breadcrumbs: React.FC<BreadcrumbsProps> = ({ homeLabel = "Dashboard", homePath = "/" }) => {
    const location = useLocation();
    const pathnames = location.pathname.split("/").filter((x) => x);

    // Skip tenant slug and app prefix (e.g., /t/:slug/accounts/...)
    const relevantPaths = pathnames.filter(p => p !== "t" && p !== "accounts" && p.length > 5);

    return (
        <nav className="sf-breadcrumbs" aria-label="Breadcrumb">
            <ol>
                <li>
                    <Link to={homePath}>{homeLabel}</Link>
                </li>
                {relevantPaths.map((name, index) => {
                    const routeTo = `/${pathnames.slice(0, pathnames.indexOf(name) + 1).join("/")}`;
                    const isLast = index === relevantPaths.length - 1;

                    return (
                        <li key={name}>
                            <LuChevronRight size={14} className="sf-breadcrumb-sep" />
                            {isLast ? (
                                <span className="sf-breadcrumb-current">{name.charAt(0).toUpperCase() + name.slice(1)}</span>
                            ) : (
                                <Link to={routeTo}>{name.charAt(0).toUpperCase() + name.slice(1)}</Link>
                            )}
                        </li>
                    );
                })}
            </ol>
        </nav>
    );
};

export default Breadcrumbs;
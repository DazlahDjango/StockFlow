// frontend/src/components/suppliers/common/SupplierBreadcrumbs.tsx

import { Link } from "react-router-dom";
import { LuChevronRight } from "react-icons/lu";

interface BreadcrumbItem {
    label: string;
    path?: string;
}

interface SupplierBreadcrumbsProps {
    items: BreadcrumbItem[];
}

const SupplierBreadcrumbs = ({ items }: SupplierBreadcrumbsProps) => {
    return (
        <nav className="sup-breadcrumbs" aria-label="Breadcrumb">
            <ul className="sup-breadcrumbs__list">
                {items.map((item, index) => {
                    const isLast = index === items.length - 1;
                    return (
                        <li key={index} className="sup-breadcrumbs__item">
                            {item.path && !isLast ? (
                                <Link to={item.path} className="sup-breadcrumbs__link">
                                    {item.label}
                                </Link>
                            ) : (
                                <span className={`sup-breadcrumbs__text ${isLast ? "sup-breadcrumbs__text--current" : ""}`}>
                                    {item.label}
                                </span>
                            )}
                            {!isLast && <LuChevronRight size={14} className="sup-breadcrumbs__separator" />}
                        </li>
                    );
                })}
            </ul>
        </nav>
    );
};

export default SupplierBreadcrumbs;
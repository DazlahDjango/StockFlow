import type { ReactNode } from "react";

type PageHeaderProps = {
    title: string;
    description?: string;
    actions?: ReactNode;
};

export const PageHeader = ({ title, description, actions }: PageHeaderProps) => {
    return (
        <header className="sf-page-header">
            <div className="sf-page-header__text">
                <h1 className="sf-page-header__title">{title}</h1>
                {description ? <p className="sf-page-header__description">{description}</p> : null}
            </div>
            {actions ? <div className="sf-page-header__actions">{actions}</div> : null}
        </header>
    );
};
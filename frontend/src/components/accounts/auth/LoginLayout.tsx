import React, { type ReactNode } from "react";
import { Link } from "react-router-dom";
import { AuthBackground } from "./AuthBackground";
import { LuBoxes } from "react-icons/lu";

interface LoginLayoutProps {
    children: ReactNode;
    title: string;
    subtitle?: string;
}

export const LoginLayout: React.FC<LoginLayoutProps> = ({ children, title, subtitle }) => {
    return (
        <AuthBackground>
            <div className="acc-auth-card">
                <div className="acc-auth-brand">
                    <Link to="/" className="acc-auth-logo">
                        <LuBoxes size={32} className="acc-text-primary" />
                        <span className="acc-auth-logo-text">StockFlow</span>
                    </Link>
                    <span className="acc-auth-descriptor">Inventory Management</span>
                </div>

                <div className="acc-auth-header">
                    <h1 className="acc-auth-title">{title}</h1>
                    {subtitle && <p className="acc-auth-subtitle">{subtitle}</p>}
                </div>

                {children}

                <div className="acc-auth-footer">
                    <p>© {new Date().getFullYear()} StockFlow. All rights reserved.</p>
                </div>
            </div>
        </AuthBackground>
    );
};

export default LoginLayout;
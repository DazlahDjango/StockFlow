import React, { type ReactNode } from "react";

interface AuthBackgroundProps {
    children: ReactNode;
}

export const AuthBackground: React.FC<AuthBackgroundProps> = ({ children }) => {
    return (
        <div className="acc-auth-bg">
            <div className="acc-auth-glow-1" />
            <div className="acc-auth-glow-2" />
            <div className="acc-auth-content">
                {children}
            </div>
        </div>
    );
};

export default AuthBackground;
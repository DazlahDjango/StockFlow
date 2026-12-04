import React from "react";
import { Outlet } from "react-router-dom";

export const AuthLayout: React.FC = () => {
    return (
        <div className="sf-auth-layout">
            <Outlet />
        </div>
    );
};

export default AuthLayout;
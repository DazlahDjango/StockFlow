import React from "react";
import { Outlet } from "react-router-dom";

export const BlankLayout: React.FC = () => {
    return (
        <div className="sf-blank-layout">
            <Outlet />
        </div>
    );
};

export default BlankLayout;
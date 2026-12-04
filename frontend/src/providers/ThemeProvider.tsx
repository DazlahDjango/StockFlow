import React, { type ReactNode, useEffect } from "react";

interface ThemeProviderProps {
    children: ReactNode;
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
    useEffect(() => {
        // Force dark mode as per UI/UX spec
        document.documentElement.classList.add("dark");
        document.documentElement.setAttribute("data-theme", "dark");
        document.documentElement.style.colorScheme = "dark";
    }, []);

    return <>{children}</>;
};

export default ThemeProvider;
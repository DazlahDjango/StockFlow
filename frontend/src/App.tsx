import React from "react";
import { RouterProvider } from "react-router-dom";
import { AppProviders } from "@/providers";
import { router } from "@/routes";
import { Toaster } from "sonner";

const App: React.FC = () => {
    return (
        <AppProviders>
            {/* The router handles all page rendering */}
            <RouterProvider router={router} />

            {/* Global Toast Container */}
            <Toaster
                position="bottom-right"
                theme="dark"
                toastOptions={{
                    style: {
                        background: "var(--sf-surface-elevated)",
                        border: "1px solid var(--sf-border)",
                        color: "var(--sf-text)",
                    },
                }}
            />
        </AppProviders>
    );
};

export default App;
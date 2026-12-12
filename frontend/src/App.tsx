import React, { Suspense } from "react";
import { RouterProvider } from "react-router-dom";
import { AppProviders } from "@/providers";
import { router } from "@/routes";
import { Toaster } from "sonner";
import { LuLoader } from "react-icons/lu";

const App: React.FC = () => {
    return (
        <AppProviders>
            <Suspense
                fallback={
                    <div className="sf-fullscreen-loader">
                        <LuLoader className="sf-spin sf-text-primary" size={32} />
                    </div>
                }
            >
                <RouterProvider router={router} />
            </Suspense>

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
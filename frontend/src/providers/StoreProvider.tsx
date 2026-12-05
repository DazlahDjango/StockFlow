import React, { useEffect, type ReactNode } from "react";
import { Provider } from "react-redux";
import { store } from "@/store";
import { restoreAuthThunk } from "@/store/accounts";

interface StoreProviderProps {
    children: ReactNode;
}

export const StoreProvider: React.FC<StoreProviderProps> = ({ children }) => {
    useEffect(() => {
        const auth = store.getState().accounts.auth;
        if (!auth.initialized && !auth.loading) {
            void store.dispatch(restoreAuthThunk());
        }
    }, []);

    return <Provider store={store}>{children}</Provider>;
};

export default StoreProvider;
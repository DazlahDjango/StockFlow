import React from "react";
import Spinner from "./Spinner";

interface LoadingScreenProps {
    message?: string;
}

export const LoadingScreen: React.FC<LoadingScreenProps> = ({ message = "Loading..." }) => {
    return (
        <div className="sf-loading-screen">
            <Spinner size="lg" />
            <p className="sf-loading-text">{message}</p>
        </div>
    );
};

export default LoadingScreen;
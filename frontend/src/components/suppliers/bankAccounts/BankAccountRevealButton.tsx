// frontend/src/components/suppliers/bankAccounts/BankAccountRevealButton.tsx

import { LuEye, LuEyeOff } from "react-icons/lu";

interface BankAccountRevealButtonProps {
    revealed: boolean;
    onToggle: () => void;
}

const BankAccountRevealButton = ({ revealed, onToggle }: BankAccountRevealButtonProps) => {
    return (
        <button
            type="button"
            className="sup-icon-btn"
            onClick={onToggle}
            title={revealed ? "Hide sensitive data" : "Reveal sensitive data"}
        >
            {revealed ? <LuEyeOff size={16} /> : <LuEye size={16} />}
        </button>
    );
};

export default BankAccountRevealButton;
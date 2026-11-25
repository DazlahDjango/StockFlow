import React from "react";
import type { UserStatus } from "@/types/accounts";
import { StatusBadge } from "../common/StatusBadge";

interface UserStatusBadgeProps {
    status: UserStatus;
}

const UserStatusBadge: React.FC<UserStatusBadgeProps> = ({ status }) => {
    return <StatusBadge status={status} />;
};

export default UserStatusBadge;
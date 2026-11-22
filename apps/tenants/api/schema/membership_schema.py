MEMBERSHIP_INVITE_REQUEST_SCHEMA = {
    "type": "object",
    "properties": {
        "email": {"type": "string", "format": "email"},
        "role": {"type": "string", "enum": ["business_owner", "operations_manager", "stock_controller", "warehouse_manager", "warehouse_staff", "procurement_officer", "sales_representative", "finance_staff", "auditor"]},
    },
    "required": ["email", "role"],
}

MEMBERSHIP_ROLE_CHANGE_REQUEST_SCHEMA = {
    "type": "object",
    "properties": {
        "role": {"type": "string", "enum": ["business_owner", "operations_manager", "stock_controller", "warehouse_manager", "warehouse_staff", "procurement_officer", "sales_representative", "finance_staff", "auditor"]},
    },
    "required": ["role"],
}
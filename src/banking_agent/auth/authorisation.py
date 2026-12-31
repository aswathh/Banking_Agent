PERMISSIONS = {
    "C001": {"ask_accounts", "ask_transactions", "ask_service"},
    "C002": {"ask_accounts", "ask_transactions"},  # view only
}


def is_allowed(customer_id: str, tool_name: str) -> bool:
    return tool_name in PERMISSIONS.get(customer_id, set())
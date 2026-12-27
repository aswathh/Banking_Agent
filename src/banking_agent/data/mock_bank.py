from datetime import date
from itertools import count

CUSTOMERS = {
    "C001": {"name": "Asha Nair", "address": "12 Lake Road, Kochi", "kyc_status": "verified"},
    "C002": {"name": "Rahul Menon", "address": "4 Hill View, Thrissur", "kyc_status": "pending"},
}

ACCOUNTS = {
    "AC1001": {"customer_id": "C001", "type": "savings", "balance": 52340.50},
    "AC1002": {"customer_id": "C002", "type": "current", "balance": 118900.00},
}

TRANSACTIONS = [
    {"id": "T1", "account_id": "AC1001", "date": date(2026, 12, 1), "amount": 60000.00, "description": "Salary"},
    {"id": "T2", "account_id": "AC1001", "date": date(2026, 12, 5), "amount": -15000.00, "description": "Rent"},
    {"id": "T3", "account_id": "AC1001", "date": date(2026, 12, 18), "amount": -2450.00, "description": "Groceries"},
    {"id": "T4", "account_id": "AC1002", "date": date(2026, 12, 10), "amount": -8200.00, "description": "Supplier payment"},
]

SERVICE_REQUESTS: list[dict] = []
_request_ids = count(1)


def _owned_account(customer_id: str, account_id: str) -> dict:
    account = ACCOUNTS.get(account_id)
    if account is None or account["customer_id"] != customer_id:
        raise ValueError("Account not found for this customer")
    return account


def get_balance(customer_id: str, account_id: str) -> float:
    return _owned_account(customer_id, account_id)["balance"]


def get_transactions(customer_id: str, account_id: str, start: date, end: date) -> list[dict]:
    _owned_account(customer_id, account_id)
    return [
        {**t, "date": t["date"].isoformat()}
        for t in TRANSACTIONS
        if t["account_id"] == account_id and start <= t["date"] <= end
    ]


def create_service_request(customer_id: str, kind: str, details: str = "") -> dict:
    if customer_id not in CUSTOMERS:
        raise ValueError("Unknown customer")
    request = {
        "id": f"SR{next(_request_ids):04d}",
        "customer_id": customer_id,
        "kind": kind,
        "details": details,
        "status": "submitted",
    }
    SERVICE_REQUESTS.append(request)
    return request
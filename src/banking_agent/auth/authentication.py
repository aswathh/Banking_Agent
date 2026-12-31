from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from banking_agent.config import settings

USERS = {"C001": "asha123", "C002": "rahul123"}  # demo only
bearer = HTTPBearer()


def login(customer_id: str, password: str) -> str:
    if customer_id not in USERS or USERS[customer_id] != password:
        raise HTTPException(401, "Invalid login")
    expires = datetime.now(timezone.utc) + timedelta(minutes=15)
    return jwt.encode({"sub": customer_id, "exp": expires},
                      settings.jwt_secret.get_secret_value(), algorithm="HS256")


def current_customer(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> str:
    try:
        claims = jwt.decode(creds.credentials,
                            settings.jwt_secret.get_secret_value(), algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    return claims["sub"]
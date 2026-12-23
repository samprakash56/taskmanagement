from pwdlib import PasswordHash
from datetime import datetime, timezone, timedelta
import jwt

from taskmanagement.core.config import SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES,ALGORITHM

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(employee_id:str, role:str) -> str:
    expiry = datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub":employee_id,
        "role":role,
        "exp":expiry
    }

    token = jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

    return token

def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]}
        )

        if not payload.get("sub"):
            return None

        return payload

    except jwt.InvalidTokenError:
        return None
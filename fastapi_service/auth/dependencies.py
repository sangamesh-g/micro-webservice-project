from fastapi import Depends, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .jwt import verify_token

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    token: str = Query(None),
):
    # Try to get token from Authorization header first
    if credentials:
        auth_token = credentials.credentials
    # Fall back to query parameter
    elif token:
        auth_token = token
    else:
        raise HTTPException(
            status_code=401,
            detail="Missing authentication token",
        )
    
    try:
        return verify_token(auth_token)
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        )
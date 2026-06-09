from jose import jwt

from dotenv import load_dotenv
import os

load_dotenv()

PUBLIC_KEY = os.getenv("JWT_PUBLIC_KEY")


def verify_token(token: str):
    return jwt.decode(
        token,
        PUBLIC_KEY,
        algorithms=["RS256"]
    )
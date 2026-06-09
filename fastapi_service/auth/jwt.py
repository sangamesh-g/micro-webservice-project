from jose import jwt

from dotenv import load_dotenv
import os

load_dotenv()

PUBLIC_KEY = os.getenv("PUBLIC_KEY")


def verify_token(token: str):
    decoded = jwt.decode(
        token,
        PUBLIC_KEY,
        algorithms=["RS256"]
    )
    return decoded
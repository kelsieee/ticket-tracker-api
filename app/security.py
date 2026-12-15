import os

from pwdlib import PasswordHash

# Read from the environment like DATABASE_URL. The default is for local development only.
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")

password_hash = PasswordHash.recommended()   # argon2


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)
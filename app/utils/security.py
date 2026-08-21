from argon2 import PasswordHasher
from jose import jwt, JWTError
import os
from dotenv import load_dotenv
from uuid import UUID
from datetime import datetime, timedelta, timezone
from app.models.user_model import User
from fastapi import Cookie, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.raise_helper import raise_error

load_dotenv()
SECRET = os.getenv("JWT_SECRET")

class Security:
    def __init__(self):
        is_testing = os.getenv("TESTING") == "1"

        self.ph = PasswordHasher(
            time_cost=1 if is_testing else 2,
            memory_cost=8 if is_testing else 19456,
            parallelism=1
        )

    def hash_password(self, password_plaintext):
        return self.ph.hash(password_plaintext)

    def verify_password(self, password_hash, password_plaintext) -> bool:
        try:
            return self.ph.verify(password_hash, password_plaintext)
        except Exception:
            return False

    def create_access_token(self, user_id: UUID):
        expire = datetime.now(timezone.utc) + timedelta(hours=1)
        payload = {
            "sub": str(user_id),
            "exp": expire
        }
        token = jwt.encode(payload, SECRET, algorithm="HS256")
        return token

    def decode_access_token(self, token):
        return jwt.decode(token, SECRET, algorithms=["HS256"])

    def get_current_user(self, access_token: str | None = Cookie(default=None), db: Session = Depends(get_db) ) -> User:
        if not access_token:
            raise_error(401, message="Not authenticated")

        try:
            payload = self.decode_access_token(access_token)
        except JWTError:
            raise_error(401, message="Invalid or expired token")
        user_id = payload.get("sub")

        if not user_id:
            raise_error(401, message="Invalid token")

        data = db.query(User).filter(User.id == user_id).first()

        if not data:
            raise_error(401, message="Not authenticated")

        return data

    def get_current_admin(self, access_token: str | None = Cookie(default=None), db: Session = Depends(get_db)):
        user = self.get_current_user(access_token=access_token, db=db)

        if user.role.name != "admin":
            raise_error(403, message="admin access required")

        return user
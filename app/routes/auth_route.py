from fastapi import APIRouter, Depends, Response
from app.database import get_db
from sqlalchemy.orm import Session
from app.models.user_model import User
from app.schemas.auth_schema import LoginRequest
from app.utils.raise_helper import raise_error
from app.utils.security import Security

router = APIRouter(prefix="/auth", tags=["Auth"])
security = Security()

@router.post("/login", status_code=200)
def login(user: LoginRequest, response: Response, db: Session = Depends(get_db)):
    data = db.query(User).filter(User.username == user.username).first()

    if not data or not security.verify_password(data.password_hash, user.password):
        raise_error(401, message="Invalid username or password")

    token = security.create_access_token(data.id)

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return {"success": True}

@router.post("/logout", status_code=200)
def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"success": True}
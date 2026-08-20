from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models.user_model import User
from app.schemas.user_schema import UserCreate, UserResponse, UserUpdate
from uuid import UUID
from app.utils.security import Security
from app.utils.raise_helper import raise_error

security = Security()
router = APIRouter(prefix="/users", tags=["Users"], dependencies=[Depends(security.get_current_user),Depends(security.get_current_admin)])

@router.get("/", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise_error(404, message="user not found", error_detail=f"user with id: {user_id} not found")
    return user

@router.post("/", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    hashed_password = security.hash_password(user.password_plaintext)

    new_user = User(
        username = user.username,
        full_name = user.full_name,
        role_id = user.role_id,
        password_hash = hashed_password
    )
    
    db.add(new_user)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()

        error_message = str(e.orig)

        if "users_role_id_fkey" in error_message:
            raise_error(400, message="Invalid role id", error_detail=f"role with id: \"{user.role_id}\" is not exists")
        elif "users_username_key" in error_message:
            raise_error(400, message="username already used", error_detail=f"username \"{user.username}\" in use")
        else:
            raise_error(400, message="Database Integrity error", error_detail=error_message)

    db.refresh(new_user)
    return new_user

@router.put("/{user_id}", response_model=UserResponse, status_code=200)
def update_user(user_id: UUID, user: UserUpdate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.id == user_id).first()
    if not existing:
        raise_error(404, message="user not found", error_detail=f"user with id: \"{user_id}\" not found")


    for key, value in user.model_dump(exclude={"password_plaintext"}, exclude_unset=True).items():
        setattr(existing, key, value)

    if user.password_plaintext:
        existing.password_hash = security.hash_password(user.password_plaintext)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()

        error_message = str(e.orig)

        if "users_username_key" in error_message:
            raise_error(400, message="username already used", error_detail=f"username \"{user.username}\" already used")
        elif "users_role_id_fkey" in error_message:
            raise_error(400, message="role is not exists", error_detail=f"role with id: \"{user.role_id}\" is not exists")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message)

    db.refresh(existing)
    return existing

@router.delete("/{user_id}", status_code=200)
def delete_user(user_id: UUID, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise_error(404, message="User not found", error_detail=f"User with id: \"{user_id}\" not found")

    db.delete(user)
    db.commit()
    return {"message": "User delete successfully"}
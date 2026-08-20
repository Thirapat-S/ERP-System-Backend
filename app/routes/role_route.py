from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.role_model import Role
from app.schemas.role_schema import RoleResponse, RoleCreate
from uuid import UUID
from app.utils.raise_helper import raise_error
from app.utils.security import Security

security = Security()
router = APIRouter(prefix="/roles", tags=["Roles"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/", response_model=list[RoleResponse])
def get_roles(db: Session = Depends(get_db)):
    return db.query(Role).all()

@router.get("/{role_id}", response_model=RoleResponse)
def get_role(role_id: UUID, db: Session = Depends(get_db)):
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise_error(404, message="role not found", error_detail=f"role with id: \"{role_id}\" not found")
    return role

@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
def create_role(role: RoleCreate, db: Session = Depends(get_db)):
    new_role = Role(**role.model_dump())

    db.add(new_role)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise_error(400, message="role name already exists", error_detail=f"role with name: \"{role.name}\" already exists")

    db.refresh(new_role)
    return new_role

@router.put("/{role_id}", response_model=RoleResponse, status_code=200)
def update_role(role_id: UUID, role: RoleCreate, db: Session = Depends(get_db)):
    existing = db.query(Role).filter(Role.id == role_id).first()
    if not existing:
        raise_error(404, message="role not found", error_detail=f"role with id: \"{role_id}\" not found")

    for key, value in role.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "roles_name_key" in error_message:
            raise_error(400, message="role name already exists", error_detail=f"role with name \"{role.name}\" already exits")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message)

    db.refresh(existing)
    return existing


@router.delete("/{role_id}", status_code=status.HTTP_200_OK)
def delete_role(role_id: UUID, db: Session = Depends(get_db)):
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise_error(404, message="role not found", error_detail=f"role with id: {role_id} not found")

    db.delete(role)
    db.commit()
    return {"message": "Role deleted successfully"}
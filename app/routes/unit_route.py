from fastapi import APIRouter, Depends
from app.database import get_db
from sqlalchemy.orm import Session
from app.models.unit_model import Unit
from app.schemas.unit_schema import UnitResponse, UnitCreate
from app.utils.raise_helper import raise_error
from uuid import UUID 

router = APIRouter(prefix="/units", tags=["Units"])

@router.get("/", response_model=list[UnitResponse], status_code=200)
def get_all_units(db: Session = Depends(get_db)):
    return db.query(Unit).all()

@router.get("/{unit_id}", response_model=UnitResponse, status_code=200)
def get_unit_by_id(unit_id: UUID, db: Session = Depends(get_db)):
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise_error(404, message="Can not found unit", error_detail=f"Can not found unit with id \"{unit_id}\"")

    return unit
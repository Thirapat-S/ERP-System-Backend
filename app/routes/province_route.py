from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.province_model import Province
from app.schemas.province_schema import ProvinceResponse
from uuid import UUID
from app.utils.raise_helper import raise_error
from typing import Annotated

router = APIRouter(prefix="/provinces", tags=["Provinces"])

@router.get("/", response_model=list[ProvinceResponse], status_code=200)
def get_all_provinces(
                    skip: Annotated[int, Query(ge=0)] = 0,
                    limit: Annotated[int, Query(ge=10)] = 10,
                    db: Session = Depends(get_db)                                             
                ):
    
    return db.query(Province).offset(skip).limit(limit).all()

@router.get("/{province_id}", response_model=ProvinceResponse, status_code=200)
def get_province_by_id(province_id: UUID, db: Session = Depends(get_db)):
    province = db.query(Province).filter(Province.id == province_id).first()

    if not province:
        raise_error(404, message="Can not found province", error_detail=f"Can not found province with id \"{province_id}\"")

    return province
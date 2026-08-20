from fastapi import APIRouter, Depends, Query
from app.database import get_db
from sqlalchemy.orm import Session, joinedload
from app.schemas.district_schema import DistrictResponse
from app.models.district_model import District
from uuid import UUID
from app.utils.raise_helper import raise_error
from typing import Annotated

router = APIRouter(prefix="/districts", tags=["Districts"])

@router.get("/", response_model=list[DistrictResponse], status_code=200)
def get_all_district(skip : Annotated[int, Query(ge=0)] = 0, 
                    limit : Annotated[int, Query(ge=0,description="Number of limit to return")] = 100, 
                    province_id: UUID | None = None, 
                    db: Session = Depends(get_db)
                    ):
 
    query = db.query(District)  

    if province_id:
        query = query.filter(District.province_id == province_id)

        if not query.all():
            raise_error(404, message="Can not found districts with this province", error_detail=f"can not found districts with province id \"{province_id}\"")

    return query.offset(skip).limit(limit).all()

@router.get("/{district_id}", response_model=DistrictResponse)
def get_districy_by_id(district_id: UUID, db: Session = Depends(get_db)):
    district = db.query(District).options(joinedload(District.province)).filter(District.id == district_id).first()    
    if not district:
        raise_error(404, message="Can not found this district", error_detail=f"Can not found district with id \"{district_id}\"")
    return district
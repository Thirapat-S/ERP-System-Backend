from fastapi import APIRouter, Depends
from app.database import get_db
from sqlalchemy.orm import Session
from app.schemas.districtSchema import DistrictResponse
from app.models.districtModel import District
from uuid import UUID
from app.utils.raiseFunc import raise_error

router = APIRouter(prefix="/districts", tags=["Districts"])

@router.get("/", response_model=list[DistrictResponse], status_code=200)
def get_all_district(province_id: UUID | None = None, db: Session = Depends(get_db)):

    query = db.query(District)

    if province_id:
        query = query.filter(District.province_id == province_id)


    return query.all()

@router.get("/{district_id}", response_model=DistrictResponse)
def get_districy_by_id(district_id: UUID, db: Session = Depends(get_db)):
    district = db.query(District).filter(District.id == district_id).first()    
    if not district:
        raise_error(404, message="Can not found this district", error_detail=f"Can not found district with id \"{district_id}\"")
    return district
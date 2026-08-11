from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.provinceModel import Province
from app.schemas.provinceSchema import ProvinceResponse

router = APIRouter(prefix="/provinces", tags=["Provinces"])

@router.get("/", response_model=list[ProvinceResponse], status_code=200)
def get_all_provinces(db: Session = Depends(get_db)):
    return db.query(Province).all()
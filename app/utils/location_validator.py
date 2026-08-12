from app.database import SessionLocal
from app.models.provinceModel import Province
from app.models.districtModel import District
from uuid import UUID


class Location:

    @staticmethod
    def isValid(province_id: UUID, district_id: UUID | None = None) -> bool :
        db = SessionLocal()
        try:
            province = db.query(Province).filter(Province.id == province_id).first()
            if not province:
                return False

            if district_id is not None:
                district = db.query(District).filter(District.id == district_id, District.province_id == province_id).first()
                if not district:
                    return False
            
            return True
        finally:
            db.close()
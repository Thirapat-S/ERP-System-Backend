from app.database import SessionLocal
from app.models.province_model import Province
from app.models.district_model import District
from sqlalchemy.orm import Session
from uuid import UUID


class Location:

    @staticmethod
    def isValid(province_id: UUID, district_id: UUID | None = None, db: Session | None = None) -> bool:
        own_session = db is None
        if own_session:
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
            if own_session:
                db.close()
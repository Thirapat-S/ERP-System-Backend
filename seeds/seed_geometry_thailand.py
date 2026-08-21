from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.province_model import Province
from app.models.district_model import District
from tests.conftest import DATABASE_URL
import json

SEED_PATH = Path(__file__).resolve().parent / "references" / "geometry_thailand.json"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def seed_geometry():
    with open(SEED_PATH, "r", encoding="utf-8") as f:
        geometry = json.load(f)

        db = SessionLocal()

        try:
            province_map = {}
            district_map = {}

            for item in geometry:
                pCode = item["provinceCode"]
                dCode = item["districtCode"]

                if pCode not in province_map:
                    province = Province(
                        name_th = item["provinceNameTh"],
                        name_en = item["provinceNameEn"]
                    )
                    db.add(province)
                    db.flush()

                    province_map[pCode] = province
                else:
                    province = province_map[pCode]

                if dCode not in district_map:
                    district = District(
                        name_th = item["districtNameTh"],
                        name_en = item["districtNameEn"],
                        province_id = province.id,
                        postal_code = item["postalCode"]
                    )

                    db.add(district)
                    district_map[dCode] = district
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

if __name__ == "__main__":
    seed_geometry()
import json
from pathlib import Path
from seeds.seed_geometry_thailand import SessionLocal
from app.models.unit_model import Unit

SEED_FILE = Path(__file__).resolve().parent / "references" / "units_seed.json"

def seed_unit():
    with open(SEED_FILE, "r", encoding="utf-8") as f:
        units = json.load(f)

        db = SessionLocal()
        try:
            existing_name = {
                name for (name,) in db.query(Unit.name_en).all()
            }

            new_items = [
                Unit(name_en=item["name_en"], name_th=item["name_th"], symbol=item["symbol"])
                for item in units
                if item["name_en"] not in existing_name
            ]

            if new_items:
                db.add_all(new_items)
                db.commit()
                print(f"Seeded {len(new_items)} new unit")
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

if __name__ == "__main__":
    seed_unit()
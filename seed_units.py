import json
from app.database import SessionLocal
from app.models.unit_model import Unit

db = SessionLocal()

with open("./data/units_seed.json", "r", encoding="utf-8") as f:
    units = json.load(f)

for item in units:
    exists = db.query(Unit).filter(Unit.symbol == item["symbol"]).first()
    if not exists:
        db.add(Unit(
            name_th=item["name_th"],
            name_en=item["name_en"],
            symbol=item["symbol"]
        ))

db.commit()
db.close()

print(f"Seeded {len(units)} units")
from seeds.seed_geometry_thailand import SessionLocal
from app.models.product_category_model import ProductCategory
import json
from pathlib import Path

SEED_FILE = Path(__file__).resolve().parent / "references" / "product_category_seed.json"

def seed_product_categories():
    with open(SEED_FILE, "r", encoding="utf-8") as f:
        product_categories = json.load(f)

    db = SessionLocal()
    try:
        existing_names = {
            name for (name,) in db.query(ProductCategory.name_en).all()
        }

        new_items = [
            ProductCategory(name_en=item["name_en"], name_th=item["name_th"])
            for item in product_categories
            if item["name_en"] not in existing_names
        ]

        if new_items:
            db.add_all(new_items)
            db.commit()
            print(f"Seeded {len(new_items)} new product categories.")
        else:
            print("No new product categories to seed.")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_product_categories()
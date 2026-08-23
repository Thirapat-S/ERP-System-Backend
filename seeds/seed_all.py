from seeds.seed_geometry_thailand import seed_geometry
from seeds.seed_product_category import seed_product_categories
from seeds.seed_units import seed_unit

def seed_all():
    seed_geometry()
    seed_unit()
    seed_product_categories()


if __name__ == "__main__":
    seed_all()
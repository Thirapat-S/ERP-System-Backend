import enum
import decimal
import uuid
import random
from uuid import UUID
import pytest
from app.utils.security import Security
from app.models.user_model import User
from app.models.district_model import District
from sqlalchemy.exc import IntegrityError
from datetime import datetime

security = Security()

class RoleRef(str, enum.Enum):
    admin = "admin"
    user = "user"

TEST_USER_ROLE_ID = "afc15c67-7a2b-43dd-a71a-a6929748f4cb"
ADMIN_ROLE_ID = "0ad99111-ce42-46d1-a551-1637ce1c5e2b"

TEST_PASSWORD = "password1234"

DISTRICT_SKIP = 0
DISTRICT_LIMIT = 40

def _unique(text: str):
    return f"{text}_{str(uuid.uuid4())}"

def payload_create_user(ref_role: str = "user"):

    role_id = ADMIN_ROLE_ID if ref_role == "admin" else TEST_USER_ROLE_ID

    return {
        "username": _unique(text="test_user"),
        "full_name": "Test User",
        "role_id": role_id,
        "password_plaintext": TEST_PASSWORD
    }

def payload_create_role(role_name: str = "test_user"):
    return {
        "name": role_name
    }

def payload_create_supplier(province_id: UUID, district_id: UUID = None):
    return {
        "company_name": _unique(text="test_company"),
        "tax_id": "",
        "contact_person": "",
        "phone_number": "",
        "email": f"{_unique(text='test_email')}@example.com",
        "address_line": "456 test address",
        "province_id": str(province_id),
        "district_id": str(district_id) if district_id else None
    }

def payload_create_customer(province_id: UUID, district_id: UUID = None):
    return {
        "name": _unique(text="test_customer"),
        "phone_number": "666000666",
        "email": f"{_unique(text="test_email")}@example.com",
        "address_line": "456 test address",
        "province_id": str(province_id),
        "district_id": str(district_id) if district_id else None
    }

def payload_create_product_category():
    return {
        "name_en": "cat_en",
        "name_th": "cate_th"
    }

def payload_create_product(category_id: UUID, unit_id: UUID):
    return {
        "sku": str(uuid.uuid4()),
        "name": "test_product",
        "type": "finished_good",
        "category_id": str(category_id),
        "unit_id": str(unit_id),
        "cost_price": 200000,
        "sale_price": None,
        "reorder_point": None,
        "is_active": True
    }

def payload_create_bom_header(product_id: UUID):
    return {
        "product_id": str(product_id),
        "version": "1.0",
        "output_qty": 10.00,
        "is_active": True
    }

def payload_create_bom_item(bom_header_id: UUID, material_id: UUID):
    return {
        "bom_header_id": str(bom_header_id),
        "material_id": str(material_id),
        "quantity": 10
    }

def payload_create_purchase_order(supplier_id: UUID, creator_id: UUID):

    class PurchaseOrderStatus(str, enum.Enum):
        draft = "draft"
        ordered = "ordered"
        partially_recived = "partially_received"
        received = "received"
        cancelled = "cancelled"

    return {
        "po_number": str(uuid.uuid4()),
        "supplier_id": str(supplier_id),
        "status": PurchaseOrderStatus.draft,
        "order_date": datetime.now().isoformat(),
        "expected_date": None,
        "created_by": str(creator_id)
    }

def create_user_bypass(db, ref_role: str = "user"):
    payload = payload_create_user(ref_role=ref_role)

    user = User(
        username=payload["username"],
        role_id=payload["role_id"],
        full_name=payload["full_name"],
        password_hash=security.hash_password(payload["password_plaintext"])
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        pytest.fail(f"Fail create user bypass: {error_message}")

    db.refresh(user)
    return user

def login(client, username: str, password: str | None = TEST_PASSWORD):
    res = client.post("/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, res.text
    return res

def get_location(client):
    district_res = client.get(f"/districts?skip={DISTRICT_SKIP}&limit={DISTRICT_LIMIT}")
    print(district_res.json())
    assert district_res.status_code == 200
    location = random.choice(district_res.json())
    return location

def get_unit(client):
    res = client.get("/units")
    assert res.status_code == 200
    unit = random.choice(res.json())
    return unit

def get_product_category(client):
    res = client.get("/product-categories")
    assert res.status_code == 200
    product_category = random.choice(res.json())
    return product_category

def get_product(client):
    unit = get_unit(client)
    category = get_product_category(client)
    payload = payload_create_product(category_id=category["id"], unit_id=unit["id"])
    res = client.post("/products", json=payload)
    print(res.json())
    assert res.status_code == 201
    data = res.json()
    return data

def get_bom_header(client):
    product = get_product(client)
    payload = payload_create_bom_header(product_id=product["id"])
    res = client.post("/bom-headers", json=payload)
    assert res.status_code == 201
    data = res.json()
    return data

def get_supplier(client):
    location = get_location(client)
    district = location
    province = location["province"]
    payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
    res = client.post("/suppliers", json=payload)
    assert res.status_code == 201
    data = res.json()
    return data

def get_user(client):
    payload = payload_create_user()
    res = client.post("/users", json=payload)
    assert res.status_code == 201
    data = res.json()
    return data
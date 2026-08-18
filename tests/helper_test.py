import enum
import uuid
from uuid import UUID
import pytest
from app.utils.security import Security
from app.models.userModel import User
from app.models.districtModel import District
from sqlalchemy.exc import IntegrityError

security = Security()

class RoleRef(str, enum.Enum):
    admin = "admin"
    user = "user"

TEST_USER_ROLE_ID = "2ed2be93-03ee-480e-a0c9-3df496aaf43e"
ADMIN_ROLE_ID = "bbfb78fc-8fcf-4267-a2cd-0ae2ee8253f2"

TEST_PASSWORD = "password1234"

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

def get_random_location(db, SKIP, LIMIT):
    districts = db.query(District).offset(SKIP).limit(LIMIT).all()
    if not districts:
        pytest.fail(f"Fail while fetch district check your database")
    return districts

def login(client, username: str, password: str | None = TEST_PASSWORD):
    res = client.post("/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, res.text
    return res
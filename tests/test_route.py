"""
Tests for every route in the ERP backend.

Covers: auth, users, roles, customers, suppliers, provinces, districts.
No new routes are defined here - every test exercises an endpoint that
already exists in app/routes.
"""

import uuid

from app.models.districtModel import District
from app.models.provinceModel import Province
from app.models.roleModel import Role
from app.utils.security import Security

security = Security()

# id of the "test_user" role seeded in the dev database (see seed scripts)
TEST_USER_ROLE_ID = "2ed2be93-03ee-480e-a0c9-3df496aaf43e"

PASSWORD = "testpass123"


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def create_role(db, name=None):
    role = Role(name=name or _unique("role"))
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def create_province(db, name=None):
    province = Province(
        name_th=name or _unique("province-th"),
        name_en=name or _unique("province-en"),
    )
    db.add(province)
    db.commit()
    db.refresh(province)
    return province


def create_district(db, province, name=None):
    district = District(
        name_th=name or _unique("district-th"),
        name_en=name or _unique("district-en"),
        province_id=province.id,
        postal_code="10100",
    )
    db.add(district)
    db.commit()
    db.refresh(district)
    return district


def create_user(client, role_id=TEST_USER_ROLE_ID, username=None, password=PASSWORD):
    payload = {
        "username": username or _unique("user"),
        "full_name": "Test User",
        "role_id": str(role_id),
        "password_plaintext": password,
    }
    res = client.post("/users", json=payload)
    assert res.status_code == 201, res.text
    return res.json()


def login(client, username, password=PASSWORD):
    res = client.post("/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, res.text
    return res


def authenticated_client(client, role_id=TEST_USER_ROLE_ID):
    """Create a user and log in so the client carries the access_token cookie."""
    user = create_user(client, role_id)
    login(client, user["username"])
    return user


def customer_payload(province, district=None, email=None):
    return {
        "name": _unique("customer"),
        "phone_number": "0812345678",
        "email": email or f"{_unique('customer')}@example.com",
        "address_line": "123 Test Street",
        "province_id": str(province.id),
        "district_id": str(district.id) if district else None,
    }


def create_customer(client, province, district=None, email=None):
    res = client.post("/customers", json=customer_payload(province, district, email=email))
    assert res.status_code == 201, res.text
    return res.json()


def supplier_payload(province, district=None, email=None, tax_id=None):
    return {
        "company_name": _unique("company"),
        "tax_id": tax_id or _unique("tax"),
        "contact_person": "John Doe",
        "phone_number": "0812345678",
        "email": email or f"{_unique('supplier')}@example.com",
        "address_line": "456 Test Street",
        "province_id": str(province.id),
        "district_id": str(district.id) if district else None,
    }


def create_supplier(client, province, district, email=None, tax_id=None):
    res = client.post("/suppliers", json=supplier_payload(province, district, email=email, tax_id=tax_id))
    assert res.status_code == 200, res.text
    return res.json()

class TestAuthRoute:

    def test_login_success(self, client):
        user = create_user(client)

        res = client.post("/auth/login", json={"username": user["username"], "password": PASSWORD})

        assert res.status_code == 200
        assert res.json() == {"success": True}
        assert "access_token" in client.cookies

    def test_login_wrong_password(self, client):
        user = create_user(client)

        res = client.post("/auth/login", json={"username": user["username"], "password": "wrong-password"})

        assert res.status_code == 401

class TestUserRoute:

    def test_get_users(self, client):
        create_user(client)

        res = client.get("/users")

        assert res.status_code == 200
        assert isinstance(res.json(), list)
        assert len(res.json()) >= 1

    def test_get_user_by_id(self, client):
        user = create_user(client)

        res = client.get(f"/users/{user['id']}")

        assert res.status_code == 200
        data = res.json()
        assert data["id"] == user["id"]
        assert data["username"] == user["username"]

    def test_get_user_not_found(self, client):
        res = client.get(f"/users/{uuid.uuid4()}")

        assert res.status_code == 404

    def test_create_user(self, client):
        payload = {
            "username": _unique("user"),
            "full_name": "test user",
            "role_id": TEST_USER_ROLE_ID,
            "password_plaintext": PASSWORD,
        }

        res = client.post("/users", json=payload)

        assert res.status_code == 201
        data = res.json()
        assert data["username"] == payload["username"]
        assert data["full_name"] == payload["full_name"]
        assert data["role_id"] == payload["role_id"]
        assert "id" in data
        assert "created_at" in data
        assert "password_plaintext" not in data

    def test_create_user_invalid_role(self, client):
        payload = {
            "username": _unique("user"),
            "full_name": "test user",
            "role_id": str(uuid.uuid4()),
            "password_plaintext": PASSWORD,
        }

        res = client.post("/users", json=payload)

        assert res.status_code == 400

    def test_create_user_duplicate_username(self, client):
        username = _unique("user")
        create_user(client, username=username)

        payload = {
            "username": username,
            "full_name": "another user",
            "role_id": TEST_USER_ROLE_ID,
            "password_plaintext": PASSWORD,
        }

        res = client.post("/users", json=payload)

        assert res.status_code == 400

    def test_update_user(self, client):
        user = create_user(client)

        update_payload = {"full_name": "after update"}
        res = client.put(f"/users/{user['id']}", json=update_payload)

        assert res.status_code == 200
        data = res.json()
        assert data["full_name"] == update_payload["full_name"]
        assert data["username"] == user["username"]
        assert data["id"] == user["id"]

    def test_update_user_not_found(self, client):
        res = client.put(f"/users/{uuid.uuid4()}", json={"full_name": "x"})

        assert res.status_code == 404

    def test_delete_user(self, client):
        user = create_user(client)

        delete_res = client.delete(f"/users/{user['id']}")

        assert delete_res.status_code == 200
        assert client.get(f"/users/{user['id']}").status_code == 404

    def test_delete_user_not_found(self, client):
        res = client.delete(f"/users/{uuid.uuid4()}")

        assert res.status_code == 404

class TestRoleRoute:

    def test_roles_require_auth(self, client):
        assert client.get("/roles").status_code == 401
        assert client.post("/roles", json={"name": "x"}).status_code == 401

    def test_get_roles(self, client):
        authenticated_client(client)

        res = client.get("/roles")

        assert res.status_code == 200
        assert isinstance(res.json(), list)

    def test_get_role_by_id(self, client, db):
        authenticated_client(client)
        role = create_role(db)

        res = client.get(f"/roles/{role.id}")

        assert res.status_code == 200
        assert res.json()["id"] == str(role.id)

    def test_get_role_not_found(self, client):
        authenticated_client(client)

        res = client.get(f"/roles/{uuid.uuid4()}")

        assert res.status_code == 404

    def test_create_role(self, client):
        authenticated_client(client)

        res = client.post("/roles", json={"name": _unique("role")})

        assert res.status_code == 201
        data = res.json()
        assert "id" in data
        assert "name" in data

    def test_create_role_duplicate_name(self, client, db):
        authenticated_client(client)
        role = create_role(db)

        res = client.post("/roles", json={"name": role.name})

        assert res.status_code == 400

    def test_update_role(self, client, db):
        authenticated_client(client)
        role = create_role(db)
        new_name = _unique("role-updated")

        res = client.put(f"/roles/{role.id}", json={"name": new_name})

        assert res.status_code == 200
        assert res.json()["name"] == new_name

    def test_update_role_not_found(self, client):
        authenticated_client(client)

        res = client.put(f"/roles/{uuid.uuid4()}", json={"name": "x"})

        assert res.status_code == 404

    def test_delete_role(self, client, db):
        authenticated_client(client)
        role = create_role(db)

        delete_res = client.delete(f"/roles/{role.id}")

        assert delete_res.status_code == 200
        assert client.get(f"/roles/{role.id}").status_code == 404

    def test_delete_role_not_found(self, client):
        authenticated_client(client)

        res = client.delete(f"/roles/{uuid.uuid4()}")

        assert res.status_code == 404

class TestCustomerRoute:

    def test_customers_require_auth(self, client):
        assert client.get("/customers").status_code == 401

    def test_get_customers(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        create_customer(client, province)

        res = client.get("/customers")

        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) == 1

    def test_get_customers_filter_by_province(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        other = create_province(db)
        create_customer(client, province)
        create_customer(client, other)

        res = client.get(f"/customers?province_id={province.id}")

        assert res.status_code == 200
        assert len(res.json()) == 1

    def test_get_customer_by_id(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        customer = create_customer(client, province)

        res = client.get(f"/customers/{customer['id']}")

        assert res.status_code == 200
        assert res.json()["id"] == customer["id"]

    def test_get_customer_not_found(self, client):
        authenticated_client(client)

        res = client.get(f"/customers/{uuid.uuid4()}")

        assert res.status_code == 404

    def test_create_customer(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)

        res = client.post("/customers", json=customer_payload(province, district))

        assert res.status_code == 201
        data = res.json()
        assert "id" in data
        assert data["province"]["id"] == str(province.id)
        assert data["district"]["id"] == str(district.id)

    def test_create_customer_invalid_province(self, client):
        authenticated_client(client)

        payload = {
            "name": _unique("customer"),
            "phone_number": "0812345678",
            "email": f"{_unique('customer')}@example.com",
            "address_line": "123 Test Street",
            "province_id": str(uuid.uuid4()),
        }

        res = client.post("/customers", json=payload)

        assert res.status_code == 400

    def test_create_customer_invalid_district(self, client, db):
        authenticated_client(client)
        province = create_province(db)

        payload = {
            "name": _unique("customer"),
            "phone_number": "0812345678",
            "email": f"{_unique('customer')}@example.com",
            "address_line": "123 Test Street",
            "province_id": str(province.id),
            "district_id": str(uuid.uuid4()),
        }

        res = client.post("/customers", json=payload)

        assert res.status_code == 400

    def test_create_customer_duplicate_email(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        email = f"{_unique('customer')}@example.com"
        create_customer(client, province, email=email)

        res = client.post("/customers", json=customer_payload(province, email=email))

        assert res.status_code == 400

    def test_update_customer(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        customer = create_customer(client, province)

        new_payload = customer_payload(province)
        res = client.put(f"/customers/{customer['id']}", json=new_payload)

        assert res.status_code == 200
        assert res.json()["name"] == new_payload["name"]

    def test_update_customer_not_found(self, client, db):
        authenticated_client(client)
        province = create_province(db)

        res = client.put(f"/customers/{uuid.uuid4()}", json=customer_payload(province))

        assert res.status_code == 404

    def test_delete_customer(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        customer = create_customer(client, province)

        delete_res = client.delete(f"/customers/{customer['id']}")

        assert delete_res.status_code == 200
        assert client.get(f"/customers/{customer['id']}").status_code == 404

    def test_delete_customer_not_found(self, client):
        authenticated_client(client)

        res = client.delete(f"/customers/{uuid.uuid4()}")

        assert res.status_code == 404
        
class TestSupplierRoute:

    def test_suppliers_require_auth(self, client):
        assert client.get("/suppliers").status_code == 401

    def test_get_suppliers(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)
        supplier = create_supplier(client, province, district)

        res = client.get("/suppliers")
        data = res.json()

        assert res.status_code == 200
        assert len(data) >= 1

        found = next((s for s in data if s["id"] == str(supplier["id"])), None)

        assert found["company_name"] == supplier["company_name"]

    def test_get_suppliers_filter_by_province(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)
        supplier = create_supplier(client, province, district)

        res = client.get(f"/suppliers?province_id={province.id}")
        data = res.json()

        assert res.status_code == 200
        assert len(data) >= 1

        found = next((s for s in data if s["id"] == str(supplier["id"])), None)
        assert found["company_name"] == supplier["company_name"]

        for s in data:
            assert s["province"]["id"] == str(province.id)

    def test_get_supplier_by_id(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)
        supplier = create_supplier(client, province, district)

        res = client.get(f"/suppliers/{supplier['id']}")

        assert res.status_code == 200
        assert res.json()["id"] == supplier["id"]

    def test_get_supplier_not_found(self, client):
        # note: the route currently raises 400 (not 404) for a missing supplier
        authenticated_client(client)

        res = client.get(f"/suppliers/{uuid.uuid4()}")

        assert res.status_code == 400

    def test_create_supplier(self, client, db):
        # note: the route declares status_code=200 for creation
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)

        res = client.post("/suppliers", json=supplier_payload(province, district))

        assert res.status_code == 200
        data = res.json()
        assert "id" in data
        assert data["province"]["id"] == str(province.id)
        assert data["district"]["id"] == str(district.id)

    def test_create_supplier_invalid_province(self, client):
        authenticated_client(client)

        payload = {
            "company_name": _unique("company"),
            "tax_id": _unique("tax"),
            "contact_person": "John Doe",
            "phone_number": "0812345678",
            "email": f"{_unique('supplier')}@example.com",
            "address_line": "456 Test Street",
            "province_id": str(uuid.uuid4()),
        }

        res = client.post("/suppliers", json=payload)

        assert res.status_code == 400

    def test_create_supplier_duplicate_email(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)
        email = f"{_unique('supplier')}@example.com"
        create_supplier(client, province, district, email=email)

        res = client.post("/suppliers", json=supplier_payload(province, district, email=email))

        assert res.status_code == 400

    def test_update_supplier(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)
        supplier = create_supplier(client, province, district)

        new_payload = supplier_payload(province, district)
        res = client.put(f"/suppliers/{supplier['id']}", json=new_payload)

        assert res.status_code == 200
        assert res.json()["company_name"] == new_payload["company_name"]

    def test_update_supplier_not_found(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)

        res = client.put(f"/suppliers/{uuid.uuid4()}", json=supplier_payload(province, district))

        assert res.status_code == 404

    def test_delete_supplier(self, client, db):
        authenticated_client(client)
        province = create_province(db)
        district = create_district(db, province)
        supplier = create_supplier(client, province, district)

        delete_res = client.delete(f"/suppliers/{supplier['id']}")

        assert delete_res.status_code == 200
        assert client.get(f"/suppliers/{supplier['id']}").status_code == 400  # route raises 400 when missing

    def test_delete_supplier_not_found(self, client):
        authenticated_client(client)

        res = client.delete(f"/suppliers/{uuid.uuid4()}")

        assert res.status_code == 404


# ---------------------------------------------------------------------------
# Provinces (public)
# ---------------------------------------------------------------------------

class TestProvinceRoute:

    def test_get_provinces(self, client, db):

        res = client.get("/provinces")

        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 1


# ---------------------------------------------------------------------------
# Districts (public)
# ---------------------------------------------------------------------------

class TestDistrictRoute:

    def test_get_districts(self, client, db):
        res = client.get("/districts")

        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_districts_filter_by_province(self, client, db):
        p1 = create_province(db)
        p2 = create_province(db)
        d1 = create_district(db, p1)
        create_district(db, p2)

        res = client.get(f"/districts?province_id={p1.id}")

        assert res.status_code == 200
        assert len(res.json()) == 1
        assert res.json()[0]["id"] == str(d1.id)

    def test_get_district_by_id(self, client, db):
        province = create_province(db)
        district = create_district(db, province)

        res = client.get(f"/districts/{district.id}")

        assert res.status_code == 200
        assert res.json()["id"] == str(district.id)

    def test_get_district_not_found(self, client):
        res = client.get(f"/districts/{uuid.uuid4()}")

        assert res.status_code == 404

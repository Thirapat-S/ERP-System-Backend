from tests.helper_test import payload_create_supplier
import uuid
import random

PROVINCE_LIMIT = 35
PROVINCE_SKIP = 0
DISTRICT_LIMIT = 30
DISTRICT_SKIP = 0

def get_location(client):
    district_res = client.get(f"/districts?skip={DISTRICT_SKIP}&limit={DISTRICT_LIMIT}")
    print(district_res.json())
    assert district_res.status_code == 200
    location = random.choice(district_res.json())
    return location

class TestSupplierRoute:
    def test_supplier_auth_require(self, client):
        res = client.post("/suppliers")
        print("\n", res.json())
        assert res.status_code == 401

    def test_supplier_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.post("/suppliers")
        print("\n", res.json())
        assert res.status_code == 403

    def test_get_supplier(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
        create_res = client.post("/suppliers", json=payload)
        print("\n",create_res.json())
        assert create_res.status_code == 201

        res = client.get("/suppliers")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_supplier_by_id(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
        create_res = client.post("/suppliers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/suppliers/{create_data["id"]}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["company_name"] == create_data["company_name"]
        assert data["email"] == create_data["email"]

    def test_create_supplier(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
        res = client.post("/suppliers", json=payload)
        assert res.status_code == 201
        data = res.json()
        assert data["company_name"] == payload["company_name"]
        assert data["email"] == payload["email"]

    def test_create_supplier_wrong_province(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_supplier(province_id=uuid.uuid4())
        res = client.post("/suppliers", json=payload)
        print(res.json())
        assert res.status_code == 400
        data = res.json()
        assert "Province" in data["detail"]["message"]

    def test_create_supplier_wrong_district(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=uuid.uuid4())
        res = client.post("/suppliers", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "District" in data["detail"]["message"]

    def test_update_supplier(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
        create_res = client.post("/suppliers", json=payload)
        assert create_res.status_code == 201

        update_payload = payload.copy()
        update_payload["company_name"] = "update_company"
        update_payload["tax_id"] = (f"tax-id_{uuid.uuid4()}")
        res = client.put(f"/suppliers/{create_res.json()["id"]}", json=update_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["company_name"] == update_payload["company_name"]
        assert data["tax_id"] == update_payload["tax_id"]

    def test_update_supplier_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
        res = client.put(f"/suppliers/{uuid.uuid4()}", json=payload)
        assert res.status_code == 404

    def test_delete_supplier(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_supplier(province_id=province["id"], district_id=district["id"])
        create_res = client.post(f"/suppliers/", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.delete(f"/suppliers/{create_data["id"]}")
        assert res.status_code == 200

    def test_delete_supplier_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")

        res = client.delete(f"/suppliers/{uuid.uuid4()}")
        assert res.status_code == 404
        
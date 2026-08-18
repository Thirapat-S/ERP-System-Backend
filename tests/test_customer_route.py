from tests.helper_test import payload_create_customer, get_location
import uuid

class TestCustomerRoute:
    def test_customer_auth_require(self, client):
        res = client.get("/customers")
        assert res.status_code == 401

    def test_customer_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/customers")
        assert res.status_code == 403

    def test_get_customer(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get("/customers")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 0

    def test_get_customer_by_id(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_customer(province_id=province["id"], district_id=district["id"])

        create_res = client.post("/customers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/customers/{create_data["id"]}")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, dict)
        assert data["id"] == create_data["id"]
        assert data["email"] == create_data["email"]

    def test_get_customer_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/customers/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_customer(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_customer(province_id=province["id"], district_id=district["id"])
        res = client.post("/customers", json=payload)
        assert res.status_code == 201

    def test_create_customer_wrong_province(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_customer(province_id=uuid.uuid4())
        res = client.post("/customers", json=payload)
        print(res.json())
        assert res.status_code == 400
        data = res.json()
        assert "Province" in data["detail"]["message"]

    def test_create_customer_wrong_district(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        province = location["province"]

        payload = payload_create_customer(province_id=province["id"], district_id=uuid.uuid4())
        res = client.post("/customers", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "District" in data["detail"]["message"]

    def test_update_customer(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_customer(province_id=province["id"], district_id=district["id"])
        create_res = client.post("/customers", json=payload)
        assert create_res.status_code == 201

        update_payload = payload.copy()
        update_payload["name"] = "update_name"
        update_payload["email"] = (f"tst_email_{uuid.uuid4()}@example.com")
        res = client.put(f"/customers/{create_res.json()["id"]}", json=update_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == update_payload["name"]
        assert data["email"] == update_payload["email"]

    def test_update_customer_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_customer(province_id=province["id"], district_id=district["id"])
        res = client.put(f"/customers/{uuid.uuid4()}", json=payload)
        assert res.status_code == 404

    def test_delete_customer(self, client, auth_client):
        auth_client(ref_role="admin")

        location = get_location(client)
        district = location
        province = location["province"]

        payload = payload_create_customer(province_id=province["id"], district_id=district["id"])
        create_res = client.post(f"/customers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.delete(f"/customers/{create_data["id"]}")
        assert res.status_code == 200

    def test_delete_customer_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")

        res = client.delete(f"/customers/{uuid.uuid4()}")
        assert res.status_code == 404
        
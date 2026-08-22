from tests.helper_test import payload_create_bom_header, get_product
import uuid

class TestBomHeaderRoute:
    def test_bom_header_auth_require(self, client):
        res = client.get("/bom-headers")
        assert res.status_code == 401

    def test_bom_header_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/bom-headers")
        assert res.status_code == 403

    def test_get_bom_header(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get("/bom-headers")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 0

    def test_get_bom_header_by_id(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])
        create_res = client.post("/bom-headers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/bom-headers/{create_data['id']}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["product_id"] == create_data["product_id"]
        assert data["version"] == create_data["version"]
        assert data["output_qty"] == create_data["output_qty"]

    def test_get_bom_header_by_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/bom-headers/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_bom_header(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])
        res = client.post("/bom-headers", json=payload)
        assert res.status_code == 201

    def test_create_bom_header_version_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])
        payload["version"] = ""

        res = client.post("/bom-headers", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "version" in data["detail"][0]["msg"]

    def test_create_bom_header_product_id_fkey(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_bom_header(product_id=uuid.uuid4())

        res = client.post("/bom-headers", json=payload)
        assert res.status_code == 400
        data = res.json()
        print(data)
        assert "Product" in data["detail"]["message"]

    def test_update_bom_header(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])

        create_res = client.post("/bom-headers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["version"] = "1.1"

        res = client.put(f"/bom-headers/{create_data['id']}", json=update_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["version"] == update_payload["version"]

    def test_update_bom_header_version_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])

        create_res = client.post("/bom-headers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["version"] = ""

        res = client.put(f"bom-headers/{create_data['id']}", json=update_payload)
        print(res.json())
        assert res.status_code == 422
        data = res.json()
        assert "version" in data["detail"][0]["msg"]

    def test_update_bom_header_product_id_fkey(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])

        create_res = client.post("/bom-headers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["product_id"] = str(uuid.uuid4())

        res = client.put(f"/bom-headers/{create_data['id']}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "Product" in data["detail"]["message"]

    def test_delete_bom_header(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_header(product_id=product["id"])

        create_res = client.post("/bom-headers", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.delete(f"/bom-headers/{create_data['id']}")
        assert res.status_code == 200

    def test_delete_bom_header_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.delete(f"/bom-headers/{uuid.uuid4()}")
        assert res.status_code == 404
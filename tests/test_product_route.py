from tests.helper_test import create_user_bypass, RoleRef, get_product_category, get_unit, payload_create_product
import uuid

class TestProductRoute:
    def test_product_auth_require(self, db, client):
        res = client.get("/products")
        print(res.json())
        assert res.status_code == 401

    def test_product_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/products")
        assert res.status_code == 403

    def test_get_product(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get("/products")
        print(res.json())
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 0

    def test_get_product_by_id(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        create_res = client.post("/products", json=payload)
        print(create_res.json())
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/products/{create_data['id']}")
        print(res.json())
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["name"] == create_data["name"]

    def test_get_product_by_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/products/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_product(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(unit_id=unit["id"], category_id=product_category["id"])
        res = client.post("/products", json=payload)
        assert res.status_code == 201

    def test_create_product_with_invalid_unit(self, client, auth_client):
        auth_client(ref_role="admin")
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=uuid.uuid4())
        res = client.post("/products", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "Unit" in data["detail"]["message"]

    def test_create_product_with_invalid_category(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)

        payload = payload_create_product(unit_id=unit["id"], category_id=uuid.uuid4())
        res = client.post("/products", json=payload)
        assert res.status_code == 400
        data = res.json()
        print(data)
        assert "Category" in data["detail"]["message"]

    def test_create_product_with_field_require(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        payload["sku"] = ""
        payload["name"] = ""
        res = client.post("/products", json=payload)
        assert res.status_code == 422
        data = res.json()
        errors = data["detail"]
        error_fields = {error["loc"][-1] for error in errors}
        assert "sku" in error_fields
        assert "name" in error_fields

    def test_update_product(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        create_res = client.post("/products", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["name"] = "product_update"
        res = client.put(f"/products/{create_data["id"]}", json=update_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["name"] == update_payload["name"]

    def test_update_product_with_invalid_category(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        print(payload)
        for key, value in payload.items():
            print(key, type(value), repr(value))
        create_res = client.post("/products", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["category_id"] = str(uuid.uuid4())
        res = client.put(f"/products/{create_data["id"]}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "Category" in data["detail"]["message"]

    def test_update_product_with_invalid_unit(self, client, auth_client):
        auth_client(ref_role="admin")
        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        create_res = client.post("/products", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["unit_id"] = str(uuid.uuid4())
        print(create_data)
        res = client.put(f"/products/{create_data['id']}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "Unit" in data["detail"]["message"]

    def test_update_product_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")

        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        res = client.put(f"/products/{uuid.uuid4()}", json=payload)
        assert res.status_code == 404

    def test_delete_product(self, client, auth_client):
        auth_client(ref_role="admin")

        unit = get_unit(client)
        product_category = get_product_category(client)

        payload = payload_create_product(category_id=product_category["id"], unit_id=unit["id"])
        create_res = client.post("/products", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.delete(f"/products/{create_data["id"]}")
        assert res.status_code == 200

    def test_delete_product_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")

        res = client.delete(f"/products/{uuid.uuid4()}")
        assert res.status_code == 400
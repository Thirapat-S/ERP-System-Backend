from tests.helper_test import payload_create_product_category

class TestProductCategory:
    def test_product_category_auth_require(self, client):
        res = client.get("/product-categories")
        assert res.status_code == 401

    def test_product_category_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")

        res = client.get("/product-categories")
        assert res.status_code == 403

    def test_get_product_category(self, client, auth_client):
        auth_client(ref_role="admin")

        res = client.get("/product-categories")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 0

    def test_get_product_category_by_id(self, client, auth_client):
        auth_client(ref_role="admin")

        payload = payload_create_product_category()
        create_res = client.post("/product-categories", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/product-categories/{create_data['id']}")
        assert res.status_code == 200
        data = res.json()

        assert data["id"] == create_data["id"]
        assert data["name_en"] == create_data["name_en"]

    def test_create_product_category(self, client, auth_client):
        auth_client(ref_role="admin")

        payload = payload_create_product_category()
        res = client.post("/product-categories", json=payload)

        assert res.status_code == 201

    def test_create_product_category_fail(self, client, auth_client):
        auth_client(ref_role="admin")

        payload = payload_create_product_category()
        payload["name_en"] = ""

        res = client.post("/product-categories", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "name_en" in data["detail"][0]["msg"]
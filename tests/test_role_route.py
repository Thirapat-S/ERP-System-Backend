from tests.helper_test import payload_create_role
import uuid

class TestRoleRoute:
    def test_role_auth_require(self, client):
        res = client.get("/users")
        assert res.status_code == 401

    def test_role_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/roles")
        assert res.status_code == 403

    def test_get_role(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role(role_name="test")
        create_res = client.post("/roles", json=payload)
        assert create_res.status_code == 201
        get_res = client.get("/roles")
        assert get_res.status_code == 200
        assert isinstance(get_res.json(), list)
        assert len(get_res.json()) >= 1

    def test_get_role_by_id(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role(role_name="test")
        create_res = client.post("/roles", json=payload)
        assert create_res.status_code == 201
        get_res = client.get(f"/roles/{create_res.json()["id"]}")
        assert get_res.status_code == 200
        assert get_res.json()["name"] == payload["name"]

    def test_get_role_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/roles/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_role(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role(role_name="test")
        create_res = client.post("/roles", json=payload)
        print(create_res.json())
        assert create_res.status_code == 201
        data = create_res.json()
        assert data["name"] == payload["name"]

    def test_create_role_field_require(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role()
        payload["name"] = ""
        create_res = client.post("/roles", json=payload)
        assert create_res.status_code == 422
        body = create_res.json()
        errors = body["detail"]
        assert any(err["loc"][-1] == "name" for err in errors)

    def test_update_role(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role(role_name="test")
        create_res = client.post("/roles", json=payload)
        assert create_res.status_code == 201
        update_payload = payload.copy()
        update_payload["name"] = "role_update_name"
        update_res = client.put(f"/roles/{create_res.json()["id"]}", json=update_payload)
        assert update_res.status_code == 200
        assert update_res.json()["name"] == update_payload["name"]

    def test_update_role_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role()
        res = client.put(f"/roles/{uuid.uuid4()}", json=payload)
        assert res.status_code == 404

    def test_delete_role(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_role(role_name="test")
        create_res = client.post("/roles", json=payload)
        assert create_res.status_code == 201
        delete_res = client.delete(f"/roles/{create_res.json()["id"]}")
        assert delete_res.status_code == 200

    def test_delete_role_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.delete(f"/roles/{uuid.uuid4()}")
        assert res.status_code == 404
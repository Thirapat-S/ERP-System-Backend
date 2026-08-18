from app.utils.security import Security
from tests.helper_test import payload_create_user, RoleRef, _unique
import uuid

security = Security()

class TestUserRoute:

    def test_user_auth_require(self, client):
        res = client.get("/users")
        assert res.status_code == 401

    def test_user_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/users")
        assert res.status_code == 403

    def test_get_user(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        create_res = client.post("/users", json=payload)
        assert create_res.status_code == 201
        assert create_res.json()["username"] == payload["username"]
        get_res = client.get("/users")
        assert get_res.status_code == 200
        assert isinstance(get_res.json(), list)
        assert len(get_res.json()) >= 1

    def test_get_user_by_id(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        res = client.post("/users", json=payload)
        assert res.status_code == 201
        get_res = client.get(f"/users/{res.json()["id"]}")
        assert get_res.status_code == 200
        data = get_res.json()
        assert data["id"] == res.json()["id"]
        assert data["username"] == res.json()["username"]

    def test_get_user_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/users/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_user(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        res = client.post("/users", json=payload)
        assert res.status_code == 201
        data = res.json()
        assert data["username"] == payload["username"]
        assert isinstance(data, dict)

    def test_create_user_role_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        payload["role_id"] = str(uuid.uuid4())
        res = client.post("/users", json=payload)
        assert res.status_code == 400

    def test_create_user_blank_validate(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        payload["username"] = ""
        res = client.post("/users", json=payload)
        assert res.status_code == 422
        body = res.json()
        errors = body["detail"]
        assert any(err["loc"][-1] == "username" for err in errors)

    def test_update_user(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        res = client.post("/users", json=payload)
        assert res.status_code == 201
        update_payload = payload.copy()
        update_payload["id"] = res.json()["id"]
        update_payload["username"] = _unique("update_test_user")
        update_res = client.put(f"/users/{update_payload["id"]}", json=update_payload)
        assert update_res.status_code == 200
        update_data = update_res.json()
        assert update_data["username"] == update_payload["username"]

    def test_update_user_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user()
        res = client.put(f"/users/{uuid.uuid4()}", json=payload)
        assert res.status_code == 404

    def test_delete_user(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        res = client.post("/users", json=payload)
        assert res.status_code == 201
        data = res.json()
        delete_res = client.delete(f"/users/{data["id"]}")
        assert delete_res.status_code == 200
        get_res = client.get(f"/users/{data["id"]}")
        assert get_res.status_code == 404

    def test_delete_user_wrong_id(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.delete(f"/users/{uuid.uuid4()}")
        assert res.status_code == 404
from tests.helper_test import create_user_bypass, TEST_PASSWORD, payload_create_user, RoleRef

class TestAuthRoute:
    def test_login_no_auth_require(self, db, client):
        user = create_user_bypass(db)

        res = client.post("/auth/login", json={
            "username": user.username,
            "password": TEST_PASSWORD
        })

        assert res.status_code == 200
        assert res.json()["success"] == True

    def test_login_wrong_password(self, client, auth_client):
        auth_client(ref_role="admin")
        payload = payload_create_user(ref_role=RoleRef.user)
        user_res = client.post("/users", json=payload)
        assert user_res.status_code == 201
        user = user_res.json()

        res = client.post("/auth/login", json={
            "username": user["username"],
            "password": "worg_password"
        })

        assert res.status_code == 401

    def test_login_wrong_username(self, client):
        res = client.post("/auth/login", json={
            "username": "wrong_username",
            "password": TEST_PASSWORD
        })

        assert res.status_code == 401

    def test_login_same_invalid_message(self, client, auth_client):
        auth_client(ref_role="admin")
        wrong_uname_res = client.post("/auth/login", json={
            "username": "wrong_username",
            "password": TEST_PASSWORD
        })

        assert wrong_uname_res.status_code == 401
        uname_error_msg = wrong_uname_res.json()["detail"]["message"]

        payload = payload_create_user(ref_role=RoleRef.user)
        create_res = client.post("/users", json=payload)
        assert create_res.status_code == 201

        wrong_pword_res = client.post("/auth/login", json={
            "username": payload["username"],
            "password": "wrong_password"
        })

        assert wrong_pword_res.status_code == 401
        pword_error_msg = wrong_pword_res.json()["detail"]["message"]
        assert uname_error_msg == pword_error_msg

    def test_logout(self, db, client, auth_client):
        user = create_user_bypass(db=db, ref_role=RoleRef.user)

        login_res = client.post("/auth/login", json={
            "username": user.username,
            "password": TEST_PASSWORD
        })

        assert login_res.status_code == 200
        assert client.cookies.get("access_token") is not None

        res = client.post("/auth/logout")

        assert res.status_code == 200
        assert client.cookies.get("access_token") is None
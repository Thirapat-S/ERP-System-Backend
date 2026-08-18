import random

LIMIT = 35
SKIP = 0

class TestProvinceRoute:
    def test_province_no_auth_require(self, client):
        res = client.get(f"/provinces?skip={SKIP}&limit={35}")
        assert res.status_code == 200

    def test_get_province(self, client):
        res = client.get(f"/provinces?skip={SKIP}&limit={LIMIT}")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_province_by_id(self, client):
        get_res = client.get(f"/provinces?skip={SKIP}&limit={LIMIT}")
        assert get_res.status_code == 200
        provinces = get_res.json()

        province = random.choice(provinces)
        res = client.get(f"/provinces/{province["id"]}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == province["id"]
        assert data["name_th"] == province["name_th"]
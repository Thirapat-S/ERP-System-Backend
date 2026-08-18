import random
import uuid

SKIP = 0
LIMIT = 40

class TestDistrictRoute:

    def test_district_no_auth_require(self, client):
        res = client.get(f"/districts?skip={SKIP}&limit={LIMIT}")
        assert res.status_code == 200

    def test_get_district(self, client):
        res = client.get(f"/districts?skip={SKIP}&limit={LIMIT}")
        assert res.status_code == 200
        assert isinstance(res.json(), list)
        assert len(res.json()) >= 1

    def test_get_district_by_province(self, client):
        province_res = client.get(f"/provinces?skip={SKIP}&limit={LIMIT}")
        assert province_res.status_code == 200
        provinces = province_res.json()
        assert isinstance(provinces, list)
        assert len(provinces) >= 1
        province = random.choice(provinces)

        district_res = client.get(f"/districts?province_id={province["id"]}")
        assert district_res.status_code == 200
        districts = district_res.json()
        assert isinstance(districts, list)
        assert len(districts) > 0
        assert all(
            d["province"]["name_th"] == province["name_th"]
            for d in districts
        )

    def test_get_district_by_province_wrong_id(self, client):
        res = client.get(f"/districts?province_id={uuid.uuid4()}")
        assert res.status_code == 404

    def test_get_district_by_id(self, client):
        province_res = client.get(f"/provinces?skip={SKIP}&limit={LIMIT}")
        assert province_res.status_code == 200
        provinces = province_res.json()
        assert len(provinces) >= 1

        province = random.choice(provinces)
        district_list_res = client.get(f"/districts?province_id={province["id"]}")
        assert district_list_res.status_code == 200
        districts = district_list_res.json()
        assert len(districts) >= 0

        target_district = random.choice(districts)

        res = client.get(f"/districts/{target_district["id"]}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == target_district["id"]
        assert data["name_th"] == target_district["name_th"]
        assert data["province_id"] == province["id"] 

    def test_get_district_wrong_id(self, client):
        res = client.get(f"/districts/{uuid.uuid4()}")
        assert res.status_code == 404
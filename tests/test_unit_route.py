import random

class TestUnitRoute:
    def test_get_unit(self, client):
        res = client.get("/units")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_unit_by_id(self, client):
        get_res = client.get("/units")
        assert get_res.status_code == 200
        get_data = get_res.json()
        assert isinstance(get_data, list)

        target_unit = random.choice(get_data)

        res = client.get(f"/units/{target_unit["id"]}")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, dict)
        assert data["id"] == target_unit["id"]
        assert data["name_th"] == target_unit["name_th"]
        assert data["name_en"] == target_unit["name_en"]
        assert data["symbol"] == target_unit["symbol"]
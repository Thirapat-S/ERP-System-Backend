from tests.helper_test import payload_create_bom_item, get_bom_header, get_product
from decimal import Decimal
import uuid

class TestBomItemRoute:
    def test_bom_item_auth_require(self, client):
        res = client.get("/bom-items")
        assert res.status_code == 401

    def test_bom_item_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/bom-items")
        assert res.status_code == 403

    def test_get_bom_item(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get("/bom-items")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 0

    def test_get_bom_item_by_id(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=product["id"])

        create_res = client.post("/bom-items", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/bom-items/{create_data['id']}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["material_id"] == create_data["material_id"]
        assert data["bom_header_id"] == create_data["bom_header_id"]

    def test_get_bom_item_by_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/bom-items/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_bom_item(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=product["id"])

        res = client.post("/bom-items", json=payload)
        assert res.status_code == 201

    def test_create_bom_item_bom_header_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        payload = payload_create_bom_item(bom_header_id=uuid.uuid4(), material_id=product["id"])

        res = client.post("/bom-items", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "BOM header" in data["detail"]["message"]

    def test_create_bom_item_material_id_fail(self, client, auth_client):
        auth_client(ref_role="admin") 
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=uuid.uuid4())

        res = client.post("/bom-items", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "Material(Product)" in data["detail"]["message"]

    def test_update_bom_item(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=product["id"])

        create_res = client.post("/bom-items", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["quantity"] = 100.00

        res = client.put(f"/bom-items/{create_data['id']}", json=update_payload)
        assert res.status_code == 200
        data = res.json()
        print(data)
        assert data["id"] == create_data["id"]
        assert Decimal(data["quantity"]) == Decimal(str(update_payload["quantity"]))

    def test_update_bom_item_bom_header_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=product["id"])

        create_res = client.post("/bom-items", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["bom_header_id"] = str(uuid.uuid4())

        res = client.put(f"/bom-items/{create_data['id']}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "BOM header" in data["detail"]["message"]

    def test_update_bom_item_material_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=product["id"])

        create_res = client.post("/bom-items", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["material_id"] = str(uuid.uuid4())

        res = client.put(f"/bom-items/{create_data['id']}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "Material(Product)" in data["detail"]["message"]

    def test_delete_bom_item(self, client, auth_client):
        auth_client(ref_role="admin")
        product = get_product(client)
        bom_header = get_bom_header(client)
        payload = payload_create_bom_item(bom_header_id=bom_header["id"], material_id=product["id"])

        create_res = client.post("/bom-items", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        print(create_data)

        res = client.delete(f"/bom-items/{create_data['id']}")
        assert res.status_code == 200

    def test_delet_bom_item_fail(self, client, auth_client):
        auth_client(ref_role="admin")

        res = client.delete(f"/bom-items/{uuid.uuid4()}")
        assert res.status_code == 404
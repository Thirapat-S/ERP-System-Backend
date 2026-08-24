from tests.helper_test import get_supplier, get_user, payload_create_purchase_order
import uuid

class TestPurchaseOrderRoute:
    def test_purchase_order_auth_require(self, client):
        res = client.get("/purchase-orders")
        assert res.status_code == 401

    def test_purchase_order_admin_access_require(self, client, auth_client):
        auth_client(ref_role="user")
        res = client.get("/purchase-orders")
        assert res.status_code == 403

    def test_get_purchase_order(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get("/purchase-orders")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)

    def test_get_purchase_order_by_id(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])
        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.get(f"/purchase-orders/{create_data['id']}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["supplier_id"] == create_data["supplier_id"]
        assert data["created_by"] == create_data["created_by"]

    def test_get_purchase_order_by_id_fail(self, client, auth_client):
        auth_client(ref_role="admin")
        res = client.get(f"/purchase-orders/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_create_purchase_order(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 201
        data = res.json()

        assert data["supplier_id"] == supplier["id"]
        assert data["created_by"] == creator["id"]
        assert data["po_number"] == payload["po_number"]
        assert data["status"] == payload["status"]

    def test_create_purchase_order_po_number_blank(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])
        payload["po_number"] = ""

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "po_number" in data["detail"][0]["msg"]

    def test_create_purchase_order_status_blank(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        payload["status"] = ""

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "status" in data["detail"][0]["loc"]

    def test_create_purchase_order_supplier_id_blank(self, client, auth_client):
        auth_client(ref_role="admin")
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=uuid.uuid4(), creator_id=creator["id"])
        payload["supplier_id"] = ""

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "supplier_id" in data["detail"][0]["loc"]

    def test_create_purchase_order_odate_blank(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])
        payload["order_date"] = ""

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "order_date" in data["detail"][0]["loc"]

    def test_create_purchase_order_created_by_blank(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=uuid.uuid4())
        payload["created_by"] = ""

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "created_by" in data["detail"][0]["loc"]

    def test_create_purchase_order_supplier_id_fkey(self, client, auth_client):
        auth_client(ref_role="admin")
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=uuid.uuid4(), creator_id=creator["id"])
        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "Supplier" in data["detail"]["message"]

    def test_create_purchase_order_created_by_fkey(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=uuid.uuid4())

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 400
        data = res.json()
        assert "Creator(User)" in data["detail"]["message"]

    def test_update_purchase_order(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["po_number"] = "PUR-STELL-STD"

        res = client.put(f"/purchase-orders/{create_data['id']}", json=update_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == create_data["id"]
        assert data["po_number"] == update_payload["po_number"]

    def test_update_purchase_order_invalid_id(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        res = client.put(f"/purchase-orders/{uuid.uuid4()}", json=payload)
        assert res.status_code == 404

    def test_update_purchase_order_invalid_supplier_id(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["supplier_id"] = str(uuid.uuid4())

        res = client.put(f"/purchase-orders/{create_data['id']}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "Supplier" in data["detail"]["message"]

    def test_update_purchase_order_invalid_created_by(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["created_by"] = str(uuid.uuid4())        

        res = client.put(f"/purchase-orders/{create_data['id']}", json=update_payload)
        assert res.status_code == 400
        data = res.json()
        assert "Creator(User)" in data["detail"]["message"]

    def test_update_purchase_order_invalid_odate(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        update_payload = payload.copy()
        update_payload["order_date"] = "dsadasd"

        res = client.put(f"/purchase-orders/{create_data['id']}", json=update_payload)
        assert res.status_code == 422
        data = res.json()
        assert "order_date" in data["detail"][0]["loc"]

    def test_delete_purchase_order(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201
        create_data = create_res.json()

        res = client.delete(f"/purchase-orders/{create_data['id']}")
        assert res.status_code == 200

        get_res = client.get(f"/purchase-orders/{create_data['id']}")
        assert get_res.status_code == 404

    def test_delete_purchase_order_invalid_id(self, client, auth_client):
        auth_client(ref_role="admin")

        res = client.delete(f"/purchase-orders/{uuid.uuid4()}")
        assert res.status_code == 404

    def test_purchase_order_invalid_status(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])
        payload["status"] = "AAA"

        res = client.post("/purchase-orders", json=payload)
        assert res.status_code == 422
        data = res.json()
        assert "status" in data["detail"][0]["loc"]

    def test_purchase_order_po_number_uqnique(self, client, auth_client):
        auth_client(ref_role="admin")
        supplier = get_supplier(client)
        creator = get_user(client)
        payload = payload_create_purchase_order(supplier_id=supplier["id"], creator_id=creator["id"])

        create_res = client.post("/purchase-orders", json=payload)
        assert create_res.status_code == 201

        create_res_sec = client.post("/purchase-orders", json=payload)
        assert create_res_sec.status_code == 400
        create_rec_sec_data = create_res_sec.json()
        assert "Purchase order number" in create_rec_sec_data["detail"]["message"]
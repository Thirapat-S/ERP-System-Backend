from fastapi import APIRouter, Depends, Query
from app.schemas.purchase_order_item_schema import PurchaseOrderItemResponse, PurchaseOrderItemCreate
from sqlalchemy.orm import Session
from app.models.purchase_order_item_model import PurchaseOrderItem
from app.models.product_model import Product
from app.models.purchase_order_model import PurchaseOrder
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.utils.security import Security
from app.utils.raise_helper import raise_error
from typing import Annotated
from uuid import UUID

security = Security()
router = APIRouter(prefix="/purchase-order-items", tag=["Purchase order items"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/purchase-order-items", response_model=list[PurchaseOrderItemResponse], status_code=200)
def get_all_purchase_order_items(
        material_id: UUID, 
        purchase_order_id: UUID, 
        db: Session = Depends(get_db),
        skip: Annotated[int, Query(ge=0)] = 0,
        limit: Annotated[int, Query(ge=30, le=100)] = 30
    ):

    if material_id:
        material = db.query(Product).filter(Product.id == material_id).first()

        if not material:
            raise_error(400, message="Material(Product) does not exists", error_detail=f"Product with id \"{material_id}\" does not exists")

    if purchase_order_id:
        purchase_order = db.query(PurchaseOrder).filter(PurchaseOrder.id == purchase_order_id).first()

        if not purchase_order:
            raise_error(400, message="Purchase order does not exists", error_detail=f"Purchase order with id \"{purchase_order_id}\" does not exists")

    query = db.query(PurchaseOrderItem)

    if material_id:
        query = query.filter(PurchaseOrderItem.material_id == material_id)
    if purchase_order_id:
        query = query.filter(PurchaseOrderItem.purchase_order_id == purchase_order_id)


    return query.offset(skip).limit(limit).all()    

@router.get("/{purchase_order_item_id}", response_model=PurchaseOrderItem, status_code=200)
def get_purchase_order_item_by_id(purchase_order_item_id: UUID, db: Session = Depends(get_db())):
    purchase_order_item = db.query(PurchaseOrderItem).filter(PurchaseOrderItem.id == purchase_order_item_id).first()

    if not purchase_order_item:
        raise_error(404, message="Purchase order item can not found", error_detail=f"Purchase order item id \"{purchase_order_item_id}\" does not exists")

    return purchase_order_item
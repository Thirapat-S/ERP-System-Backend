from fastapi import APIRouter, Depends
from app.models.purchase_order_model import PurchaseOrder
from app.models.supplier_model import Supplier
from app.models.user_model import User
from app.schemas.purchase_order_schema import PurchaseOrderCreate, PurchaseOrderResponse
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.utils.raise_helper import raise_error
from sqlalchemy.orm import Session
from app.utils.security import Security
from uuid import UUID


security = Security()
router = APIRouter(prefix="/purchase-orders", tags=["Purchase orders"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/", response_model=list[PurchaseOrderResponse], status_code=200)
def get_all_purchase_order(supplier_id: UUID | None = None, created_by: UUID | None = None, db: Session = Depends(get_db)):

    if supplier_id:
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if not supplier:
            raise_error(
                400,
                message="Supplier not found",
                error_detail=f"Supplier with id \"{supplier_id}\" does not exists"
            )

    if created_by:
        creator = db.query(User).filter(User.id == created_by).first()
        if not creator:
            raise_error(
                400,
                message="Creator not found",
                error_detail=f"Creator with id \"{created_by}\" does not exists"
            )    

    query = db.query(PurchaseOrder)

    if supplier_id:
        query = query.filter(PurchaseOrder.supplier_id == supplier_id)
    if created_by:
        query = query.filter(PurchaseOrder.created_by == created_by)

    return query.all()

@router.get("/{purchase_order_id}", response_model=PurchaseOrderResponse, status_code=200)
def get_purchase_order_by_id(purchase_order_id: UUID, db: Session = Depends(get_db)):
    purchase_order = db.query(PurchaseOrder).filter(PurchaseOrder.id == purchase_order_id).first()
    if not purchase_order:
        raise_error(
            404,
            message="Purchase order not found",
            error_detail=f"Purchase order with id \"{purchase_order_id}\" does not exists"
        )

    return purchase_order

@router.post("/", response_model=PurchaseOrderResponse, status_code=201)
def create_purchase_order(purchase_order: PurchaseOrderCreate, db: Session = Depends(get_db)):
    new_purchase_order = PurchaseOrder(**purchase_order.model_dump())

    db.add(new_purchase_order)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "purchase_orders_po_number_key" in error_message:
            raise_error(
                400,
                message="Purchase order number is already exists",
                error_detail=f"Purchase order number \"{purchase_order.po_number}\" already exists"
            )
        elif "purchase_orders_supplier_id_fkey" in error_message:
            raise_error(
                400,
                message="Supplier does not exists",
                error_detail=f"Supplier with id \"{purchase_order.supplier_id}\" does not exists" 
            )
        elif "purchase_orders_created_by_fkey" in error_message:
            raise_error(
                400,
                message="Creator(User) does not exists",
                error_detail=f"Creator(Users) with id \"{purchase_order.created_by}\" does not exists"
            )
        else:
            raise_error(
                400,
                message="Database integrity error",
                error_detail=error_message
            )

    db.refresh(new_purchase_order)
    return new_purchase_order

@router.put("/{purchase_order_id}", response_model=PurchaseOrderResponse, status_code=200)
def update_purchase_order(purchase_order_id: UUID, purchase_order: PurchaseOrderCreate, db: Session = Depends(get_db)):
    existing = db.query(PurchaseOrder).filter(PurchaseOrder.id == purchase_order_id).first()

    if not existing:
        raise_error(
            404,
            message="Purchase order not found",
            error_detail=f"Purchase order with \"{purchase_order_id}\" does not exists"
        )

    for key, value in purchase_order.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "purchase_orders_po_number_key" in error_message:
            raise_error(
                400,
                message="Purchase order number is already exists",
                error_detail=f"Purchase order number \"{purchase_order.po_number}\" already exists"
            )
        elif "purchase_orders_supplier_id_fkey" in error_message:
            raise_error(
                400,
                message="Supplier does not exists",
                error_detail=f"Supplier with id \"{purchase_order.supplier_id}\" does not exists" 
            )
        elif "purchase_orders_created_by_fkey" in error_message:
            raise_error(
                400,
                message="Creator(User) does not exists",
                error_detail=f"Creator(Users) with id \"{purchase_order.created_by}\" does not exists"
            )
        else:
            raise_error(
                400,
                message="Database integrity error",
                error_detail=error_message
            )

    return existing

@router.delete("/{purchase_order_id}", status_code=200)
def delete_purchase_order(purchase_order_id: UUID, db: Session = Depends(get_db)):
    purchase_order = db.query(PurchaseOrder).filter(PurchaseOrder.id == purchase_order_id).first()

    if not purchase_order:
        raise_error(
            404,
            message="Purchase order not found",
            error_detail=f"Purchase order with \"{purchase_order_id}\" does not exists"
        )

    db.delete(purchase_order)
    db.commit()
    return {"message": "Purchase order deleted successfully"}
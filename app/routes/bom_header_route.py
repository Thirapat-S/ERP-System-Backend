from fastapi import APIRouter, Depends, Query
from typing import Annotated
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from app.models.product_model import Product
from app.models.bom_header_model import BomHeader
from app.database import get_db
from app.schemas.bom_header_schema import BomHeaderCreate, BomHeaderResponse
from uuid import UUID
from app.utils.raise_helper import raise_error
from app.utils.security import Security

security = Security()
router = APIRouter(prefix="/bom-headers", tags=["Bom Headers"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/", response_model=list[BomHeaderResponse], status_code=200)
def get_all_bom_header(
    is_active: bool | None = None, 
    product_id: UUID | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=10, le=100)] = 10,
    db: Session = Depends(get_db)
):
    query = db.query(BomHeader).options(joinedload(BomHeader.product))

    if product_id:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product_id:
            raise_error(400, message="Bom header cannot found with product id", error_detail=f"Bom header cannot found with product id \"{product_id}\"")

        query = query.filter(BomHeader.product_id == product_id)

    if is_active is not None:
        query = query.filter(BomHeader.is_active == is_active)

    return query.offset(skip).limit(limit).all()

@router.get("/{bom_header_id}", response_model=BomHeaderResponse, status_code=200)
def get_bom_header_by_id(
    bom_header_id: UUID,
    db: Session = Depends(get_db)
):
    bom_header = db.query(BomHeader).filter(BomHeader.id == bom_header_id).options(joinedload(BomHeader.product)).first()
    if not bom_header:
        raise_error(404, message="Can not found bom header", error_detail=f"Can not found bom header \"{bom_header_id}\"")
    return bom_header

@router.post("/", response_model=BomHeaderResponse, status_code=201)
def create_bom_header(
    bom_header : BomHeaderCreate,
    db: Session = Depends(get_db)
):
    new_bom_header = BomHeader(**bom_header.model_dump())

    db.add(new_bom_header)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "bom_headers_product_id_fkey" in error_message:
            raise_error(400, message="Product is not exists", error_detail=f"Product id \"{bom_header.product_id}\" is not exists")
        else:
            raise_error(400, message="Database Integrity error", error_detail=error_message)

    db.refresh(new_bom_header)
    return new_bom_header

@router.put("/{bom_header_id}", response_model=BomHeaderResponse, status_code=200)
def update_bom_header(bom_header_id: UUID, bom_header: BomHeaderCreate, db: Session = Depends(get_db)):
    existing = db.query(BomHeader).filter(BomHeader.id == bom_header_id).first()

    if not existing:
        raise_error(400, message="This Bom header is not exsits", error_detail=f"Bom header id \"{bom_header_id}\" is not exists")

    for key, value in bom_header.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "bom_headers_product_id_fkey" in error_message:
            raise_error(400, message="Product is not exists", error_detail=f"Product id \"{bom_header.product_id}\" is not exists")
        else:
            raise_error(400, message="Database Integrity error", error_detail=error_message)

    db.refresh(existing)
    return existing

@router.delete("/{bom_header_id}", status_code=200)
def delete_bom_header(bom_header_id: UUID, db: Session = Depends(get_db)):
    bom_header = db.query(BomHeader).filter(BomHeader.id == bom_header_id).first()

    if not bom_header:
        raise_error(404, message="Can not found BOM header", error_detail=f"Can not found BOM header id \"{bom_header_id}\"")

    db.delete(bom_header)
    db.commit()
    return {"message": "BOM header deleted successfully"}
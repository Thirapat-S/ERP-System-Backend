from fastapi import APIRouter, Depends
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.bom_item_model import BomItem
from app.models.bom_header_model import BomHeader
from app.schemas.bom_item_schema import BomItemCreate, BomItemResponse
from app.utils.raise_helper import raise_error
from app.utils.security import Security
from uuid import UUID

security = Security()
router = APIRouter(prefix="/bom-items", tags=["BOM Items"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/", response_model=list[BomItemResponse], status_code=200)
def get_all_bom_item(bom_header_id: UUID | None = None ,db: Session = Depends(get_db)):

    query = db.query(BomItem)

    if bom_header_id:
        bom_header = db.query(BomHeader).filter(BomHeader.id == bom_header_id).first()
        if not bom_header_id:
            raise_error(404, message="BOM item can not found with BOM header id", error_detail=f"BOM item can not found with BOM header id \"{bom_header_id}\"")
        query = query.filter(BomItem.bom_header_id == bom_header_id)

    return query.all()

@router.get("/{bom_item_id}", response_model=BomItemResponse, status_code=200)
def get_bom_item(bom_item_id: UUID, db: Session = Depends(get_db)):
    bom_item = db.query(BomItem).filter(BomItem.id == bom_item_id).first()

    if not bom_item:
        raise_error(404, message="BOM item can not found", error_detail=f"BOM item can not found with id \"{bom_item_id}\"")

    return bom_item

@router.post("/", response_model=BomItemResponse, status_code=201)
def create_bom_item(bom_item: BomItemCreate, db: Session = Depends(get_db)):
    new_bom_item = BomItem(**bom_item.model_dump())

    db.add(new_bom_item)

    try: 
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "bom_items_bom_header_id_fkey" in error_message:
            raise_error(400, message="BOM header is not exists", error_detail=f"BOM header id \"{bom_item.bom_header_id}\" is not exists")
        elif "bom_items_material_id_fkey" in error_message:
            raise_error(400, message="Material(Product) is not exists", error_detail=f"Material(Product) id \"{bom_item.material_id}\" is not exists")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message) 

    db.refresh(new_bom_item)
    return new_bom_item

@router.put("/{bom_item_id}", response_model=BomItemResponse, status_code=200)
def update_bom_item(bom_item_id: UUID, bom_item: BomItemCreate, db: Session = Depends(get_db)):
    existing = db.query(BomItem).filter(BomItem.id == bom_item_id).first()

    if not existing:
        raise_error(404, message="Can not found BOM item", error_detail=f"Can not found BOM item id \"{bom_item_id}\"")

    for key, value in bom_item.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "bom_items_bom_header_id_fkey" in error_message:
            raise_error(400, message="BOM header is not exists", error_detail=f"BOM header id \"{bom_item.bom_header_id}\" is not exists")
        elif "bom_items_material_id_fkey" in error_message:
            raise_error(400, message="Material(Product) is not exists", error_detail=f"Material(Product) id \"{bom_item.material_id}\" is not exists")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message) 
    db.refresh(existing)
    return existing

@router.delete("/{bom_item_id}", status_code=200)
def delete_bom_item(bom_item_id: UUID, db: Session = Depends(get_db)):
    bom_item = db.query(BomItem).filter(BomItem.id == bom_item_id).first()

    if not bom_item:
        raise_error(404, message="Can not found BOM item", error_detail=f"Can not found BOM item id \"{bom_item_id}\"")

    db.delete(bom_item)
    db.commit()
    return {"message": "BOM item deleted successfully"}
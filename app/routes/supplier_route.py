from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models.supplier_model import Supplier
from app.schemas.supplier_schema import SupplierCreate, SupplierResponse
from app.utils.raise_helper import raise_error
from app.models.district_model import District
from app.models.province_model import Province
from app.utils.location_validator import Location
from uuid import UUID
from app.utils.security import Security

security = Security()
router = APIRouter(prefix="/suppliers", tags=["Suppliers"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/", response_model=list[SupplierResponse], status_code=200)
def get_all_suppliers(district_id: UUID | None = None, province_id: UUID | None = None, db: Session = Depends(get_db)):

    if province_id:
        province = db.query(Province).filter(Province.id == province_id).first()

        if not province:
            raise_error(
                400,
                message="Province not found",
                error_detail=f"Province with id \"{province_id}\" does not exists"
            )

    if district_id:

        district = db.query(District).filter(District.id == district_id).first()

        if not district:
            raise_error(400, message="District not found", error_detail=f"District with id \"{district_id}\" does not exists") 

        if province_id and district.province_id != province_id:
            raise_error(
                400,
                message="District does not belong to this province",
                error_detail="The specified district is not part of the specified province",
            )
    query = db.query(Supplier)

    if province_id:
        query = query.filter(Supplier.province_id == province_id)

    if district_id:
        query = query.filter(Supplier.district_id == district_id)

    return query.all()

@router.get("/{supplier_id}", response_model=SupplierResponse, status_code=200)
def get_supplier(supplier_id: UUID, db: Session = Depends(get_db)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise_error(400, message="Supplier not found", error_detail=f"Supplier with id \"{supplier_id}\" not found")
    return supplier

@router.post("/", response_model=SupplierResponse, status_code=201)
def create_supplier(supplier: SupplierCreate, db: Session = Depends(get_db)):
    province = db.query(Province).filter(Province.id == supplier.province_id).first()
    if not province:
        raise_error(400, message="Province is not exists", error_detail=f"Province with id \"{supplier.province_id}\" is not exists")

    if supplier.district_id:
        district = db.query(District).filter(District.id == supplier.district_id).first()
        if not district:
            raise_error(400, message="District is not exists", error_detail=f"District with id \"{supplier.district_id}\" is not exists")
        if district.province_id != supplier.province_id:
            raise_error(
                400,
                message="District does not belong to this province",
                error_detail="The specified district is not part of the specified province",
            )

    new_supplier = Supplier(**supplier.model_dump())

    db.add(new_supplier)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "suppliers_tax_id_key" in error_message:
            raise_error(400, message="Tax id already used", error_detail=f"Tax is \"{supplier.tax_id}\" already used")
        elif "suppliers_email_key" in error_message:
            raise_error(400, message="Email already used", error_detail=f"Email \"{supplier.email}\" already used")
        else:
            raise_error(400, error_detail="Database integrity error", error_message=error_message)

    db.refresh(new_supplier)
    return new_supplier

@router.put("/{supplier_id}", response_model=SupplierResponse, status_code=200)
def update_supplier(supplier_id: UUID, supplier: SupplierCreate, db: Session = Depends(get_db)):

    existing = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not existing:
        raise_error(404, message="Supplier not found", error_detail=f"Supplier with id \"{supplier_id}\" does not exists")

    province = db.query(Province).filter(Province.id == supplier.province_id).first()
    if not province:
        raise_error(400, message="Province is not exists", error_detail=f"Province with id \"{supplier.province_id}\" is not exists")

    if supplier.district_id:
        district = db.query(District).filter(District.id == supplier.district_id).first()
        if not district:
            raise_error(400, message="District is not exists", error_detail=f"District with id \"{supplier.district_id}\" is not exists")
        if district.province_id != supplier.province_id:
            raise_error(
                400,
                message="District does not belong to this province",
                error_detail="The specified district is not part of the specified province",
            )

    for key, value in supplier.model_dump().items():
        setattr(existing, key, value)
        
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "suppliers_tax_id_key" in error_message:
            raise_error(400, message="Tax already used", error_detail=f"Tax \"{supplier.tax_id}\" already used")
        elif "suppliers_email_key" in error_message:
            raise_error(400, message="Email already used", error_detail=f"Email \"{supplier.email}\" already used")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message)

    db.refresh(existing)
    return existing

@router.delete("/{supplier_id}", status_code=200)
def delete_supplier(supplier_id, db: Session = Depends(get_db)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise_error(404, message="Supplier not found", error_detail=f"Supplier with id \"{supplier_id}\" not found")

    db.delete(supplier)
    db.commit()
    return {"message": f"Supplier id \"{supplier_id}\" deleted successfully"}
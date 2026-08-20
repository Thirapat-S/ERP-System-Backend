from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models.product_category_model import ProductCategory
from app.schemas.product_category_schema import ProductCategoryResponse, ProductCategoryCreate
from app.utils.raise_helper import raise_error
from app.utils.security import Security
import uuid

security = Security()
router = APIRouter(prefix="/product-categories", tags=["Product-Categories"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/",  response_model=list[ProductCategoryResponse] ,status_code=200)
def get_all_product_categories(db: Session = Depends(get_db)):
    return db.query(ProductCategory).all()

@router.get("/{product_category_id}", response_model=ProductCategoryResponse, status_code= 200)
def get_product_category_by_id(product_category_id: uuid.UUID, db: Session = Depends(get_db)):
    product_category = db.query(ProductCategory).filter(ProductCategory.id == product_category_id).first()

    if not product_category:
        raise_error(404, message="Can not found product category", error_detail=f"Can not found product category with id \"{product_category_id}\"")

    return product_category

@router.post("/", response_model=ProductCategoryResponse, status_code=201)
def create_product_category(product_category: ProductCategoryCreate, db: Session = Depends(get_db)):
    new_product_category = ProductCategory(**product_category.model_dump())

    db.add(new_product_category)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise_error(400, message="Database Integrity error", error_detail=str(e.orig))

    db.refresh(new_product_category)
    return new_product_category

@router.put("/{product_category_id}", response_model=ProductCategoryResponse, status_code=200)
def update_product_category(product_category_id: uuid.UUID ,product_category: ProductCategoryCreate, db: Session = Depends(get_db)):
    existing = db.query(ProductCategory).filter(ProductCategory.id == product_category_id).first()
    if not existing:
        raise_error(400, message="Product category not found", error_detail=f"Product category with id \"{product_category_id}\" not found")

    for key, value in product_category.model_dump().items():
        setattr(existing, key, value)

    db.add(existing)

    try: 
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise_error(400, message="Database integrity error", error_detail=str(e.orig))

    db.refresh(existing)
    return existing

@router.delete("/{product_category_id}", status_code=200)
def delete_product_category(product_category_id: uuid.UUID, db: Session = Depends(get_db)):
    product_category = db.query(ProductCategory).filter(ProductCategory.id == product_category_id).first()

    if not product_category:
        raise_error(404, message="Can not found product category", error_detail=f"Can not found product category with id \"{product_category_id}\"")

    db.delete(product_category)
    db.commit()
    return {"massage": f"Product category id \"{product_category_id}\" deleted successfully"}
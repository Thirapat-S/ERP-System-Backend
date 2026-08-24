from fastapi import APIRouter, Depends, Query
from app.database import get_db
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from app.models.product_model import Product
from app.schemas.product_schema import ProductCreate, ProductResponse
from app.models.product_category_model import ProductCategory
from app.models.unit_model import Unit
from typing import Annotated
from app.utils.raise_helper import raise_error
from app.utils.security import Security
from uuid import UUID 

security = Security()
router = APIRouter(prefix="/products", tags=["Products"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

@router.get("/", response_model=list[ProductResponse], status_code=200)
def get_all_products(
        skip: Annotated[int, Query(ge=0)] = 0,
        limit: Annotated[int, Query(ge=10, le=100)] = 10,
        category_id: UUID | None = None,
        is_active: bool | None = None,
        db: Session = Depends(get_db)
    ):

    query = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.unit)
    )

    if category_id:
        category = db.query(ProductCategory).filter(ProductCategory.id == category_id).first()
        if not category:
            raise_error(400, message="Can not found product with this category", error_detail=f"Can not found product with category id \"{category_id}\"")

        query = query.filter(Product.category_id == category_id)

    if is_active is not None:
        query = query.filter(Product.is_active == is_active)

    return query.offset(skip).limit(limit).all()

@router.get("/{product_id}", response_model=ProductResponse, status_code=200)
def get_product_by_id(product_id: UUID, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise_error(404, message="Can not found product", error_detail=f"Can not found product with id \"{product_id}\"")

    return product

@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    category_exists = db.query(ProductCategory).filter(ProductCategory.id == product.category_id).first()
    if not category_exists:
        raise_error(400, message="Category is not exists", error_detail=f"Category id \"{product.category_id}\" is not exists")

    unit_exists = db.query(Unit).filter(Unit.id == product.unit_id).first()
    if not unit_exists:
        raise_error(400, message="Unit is not exists", error_detail=f"Unit id \"{product.unit_id}\" is not exists")
    
    new_product = Product(**product.model_dump())

    db.add(new_product)

    try: 
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "products_category_id_fkey" in error_message:
            raise_error(400, message="This category is not exists", error_detail=f"Category with id \"{product.category_id}\" is not exists")
        elif "products_unit_id_fkey" in error_message:
            raise_error(400, message="This unit is not exists", error_detail=f"Unit with id \"{product.unit_id}\" is not exists")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message)

    db.refresh(new_product)
    return new_product

@router.put("/{product_id}", response_model=ProductResponse, status_code=200)
def update_product(product_id: UUID ,product: ProductCreate, db: Session = Depends(get_db)):
    category_exists = db.query(ProductCategory).filter(ProductCategory.id == product.category_id).first()
    if not category_exists:
        raise_error(400, message="Category is not exists", error_detail=f"Category with id \"{product.category_id}\" does not exists")

    unit_exists = db.query(Unit).filter(Unit.id == product.unit_id).first()
    if not unit_exists:
        raise_error(400, message="Unit is not exists", error_detail=f"Unit with id \"{product.unit_id}\" does not exists")


    existing = db.query(Product).filter(Product.id == product_id).first()

    if not existing:
        raise_error(404, message="Can not found product", error_detail=f"Can not found product id \"{product_id}\"")

    for key, value in product.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "products_category_id_fkey" in error_message:
            raise_error(400, message="This category is not exists", error_detail=f"Category with id \"{product.category_id}\" is not exists")
        elif "products_unit_id_fkey" in error_message:
            raise_error(400, message="This unit is not exists", error_detail=f"Unit with id \"{product.unit_id}\" is not exists")
        else:
            raise_error(400, message="Database integrity error", error_detail=error_message)

    db.refresh(existing)

    print("unit_id:", existing.unit_id)
    print("unit:", existing.unit)

    print("category_id:", existing.category_id)
    print("category:", existing.category)

    return existing                                         

@router.delete("/{product_id}", status_code=200)
def delete_product(product_id: UUID, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise_error(400, message="Product is not exists", error_detail=f"Product with id \"{product_id}\" is not exists")

    db.delete(product)
    db.commit()
    return {"message": "Product delete successfully"}
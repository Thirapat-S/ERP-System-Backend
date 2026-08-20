from fastapi import APIRouter, Depends, Query
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.product_model import Product
from app.schemas.product_schema import ProductCreate, ProducResponse
from app.models.product_category_model import ProductCategory
from app.models.unit_model import Unit
from typing import Annotated
from app.utils.raise_helper import raise_error
import uuid

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/products", response_model=ProducResponse, status_code=200)
def get_all_products(
        skip: Annotated[int, Query(ge=0)] = 0,
        limit: Annotated[int, Query(ge=10)] = 10,
        category_id: uuid.UUID = None,
        db: Session = Depends(get_db)
    ):

    query = db.query(Product)

    if category_id:
        category = db.query(ProductCategory).filter(ProductCategory.id == category_id).first()
        if not category:
            raise_error(404, message="Can not found product with this category", error_detail=f"Can not found product with category id \"{category_id}\"")

        query = query.filter(Product.category_id == category_id)

    return query.offset(skip).limit(limit).all()

@router.get("/{product_id}", response_model=ProducResponse, status_code=200)
def get_product_by_id(product_id: uuid.UUID, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise_error(404, message="Can not found product", error_detail=f"Can not found product with id \"{product_id}\"")

@router.post("/", response_model=ProducResponse, status_code=201)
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
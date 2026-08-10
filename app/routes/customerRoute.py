from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.customerSchema import CustomerCreate, CustomerResponse
from app.models.customerModel import Customer
from uuid import UUID
from app.utils.raiseFunc import raise_error

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("/", response_model=list[CustomerResponse], status_code=200)
def get_customers(db: Session = Depends(get_db)):
    return db.query(Customer).all()

@router.get("/{customer_id}", response_model=CustomerResponse, status_code=200)
def get_customer(customer_id: UUID, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise_error(404, message="Customer not found", error_detail=f"Customer with id: \"{customer_id}\" not found")
    return customer

@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    new_customer = Customer(**customer.model_dump())

    db.add(new_customer)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise_error(400, message="Database integrity error", error_detail=str(e.orig))
    db.refresh(new_customer)
    return new_customer

@router.put("/{customer_id}", response_model=CustomerResponse, status_code=200)
def update_customer(customer_id: UUID, customer: CustomerCreate, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter(Customer.id == customer_id).first()
    if not existing:
        raise_error(404, message="Customer is not exists")

    for key, value in customer.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise_error(400, message="Database integrity error", error_detail=str(e.orig))

    db.refresh(existing)
    return existing

@router.delete("/{customer_id}", status_code=200)
def delete_customer(customer_id: UUID, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()    
    if not customer:
        raise_error(404, message="Customer not found", error_detail=f"Customer with id: \"{customer_id}\" not found")

    db.delete(customer)
    db.commit()
    return {"message": "Customer deleted successfully"}
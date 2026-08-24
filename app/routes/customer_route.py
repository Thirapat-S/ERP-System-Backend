from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.customer_schema import CustomerCreate, CustomerResponse
from app.models.customer_model import Customer
from app.models.province_model import Province
from app.models.district_model import District
from uuid import UUID
from app.utils.raise_helper import raise_error
from app.utils.security import Security


security = Security()
router = APIRouter(prefix="/customers", tags=["Customers"], dependencies=[Depends(security.get_current_user), Depends(security.get_current_admin)])

# get all customers
@router.get("/", response_model=list[CustomerResponse], status_code=200)
def get_customers(district_id: UUID | None = None, province_id: UUID | None = None, db: Session = Depends(get_db)):

    if province_id:
        province = db.query(Province).filter(Province.id == province_id).first()

        if not province:
            raise_error(
                404,
                message="Province not found",
                error_detail=f"Province with id \"{province_id}\" does not exists"
            )

    if district_id:

        district = db.query(District).filter(District.id == district_id).first()

        if not district:
            raise_error(404, message="District not found", error_detail=f"District with id \"{district_id}\" does not exists") 

        if province_id and district.province_id != province_id:
            raise_error(
                400,
                message="District does not belong to this province",
                error_detail="The specified district is not part of the specified province",
            )

    query = db.query(Customer)

    if province_id:
        query = query.filter(Customer.province_id == province_id)

    if district_id:
        query = query.filter(Customer.district_id == district_id)

    return query.all()


#get customer by id
@router.get("/{customer_id}", response_model=CustomerResponse, status_code=200)
def get_customer(customer_id: UUID, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise_error(404, message="Customer not found", error_detail=f"Customer with id: \"{customer_id}\" not found")
    return customer

#create customer 
@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    province = db.query(Province).filter(Province.id == customer.province_id).first()
    if not province:
        raise_error(400, message="Province is not exists", error_detail=f"Province with id \"{customer.province_id}\" is not exists")

    if customer.district_id:
        district = db.query(District).filter(District.id == customer.district_id).first()
        if not district:
            raise_error(400, message="District is not exists", error_detail=f"District with id \"{customer.district_id}\" is not exists")

    new_customer = Customer(**customer.model_dump())
    db.add(new_customer)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "customers_email_key" in error_message:
            raise_error(400, message="This email already used", error_detail=f"Email \"{customer.email}\" already used")
        else:
            raise_error(400, message="Database integrity error", error_detail=str(e.orig))

    db.refresh(new_customer)
    return new_customer

#update customer
@router.put("/{customer_id}", response_model=CustomerResponse, status_code=200)
def update_customer(customer_id: UUID, customer: CustomerCreate, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter(Customer.id == customer_id).first()
    if not existing:
        raise_error(404, message="Customer is not exists", error_detail=f"Can not found customer with id \"{customer_id}\"")

    province = db.query(Province).filter(Province.id == customer.province_id).first()
    if not province:
        raise_error(400, message="Invalid province", error_detail=f"Province with id \"{customer.province_id}\" does not exist")

    if customer.district_id:
        district = db.query(District).filter(District.id == customer.district_id).first()
        if not district:
            raise_error(400, message="Invalid district", error_detail=f"District with id \"{customer.district_id}\" does not exist")

    for key, value in customer.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig)

        if "customers_email_key" in error_message:
            raise_error(400, message="This email already used", error_detail=f"Email \"{customer.email}\" already used")
        else:
            raise_error(400, message="Database integrity error", error_detail=str(e.orig))

    db.refresh(existing)
    return existing

#delete customer
@router.delete("/{customer_id}", status_code=200)
def delete_customer(customer_id: UUID, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()    
    if not customer:
        raise_error(404, message="Customer not found", error_detail=f"Customer with id: \"{customer_id}\" not found")

    db.delete(customer)
    db.commit()
    return {"message": "Customer deleted successfully"}
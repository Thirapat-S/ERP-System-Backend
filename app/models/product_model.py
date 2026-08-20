from sqlalchemy import Column, String, Numeric, Boolean, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid 
import enum

class ProductTypes(str, enum.Enum):
    raw_material = "raw_material"
    finished_good = "finished_good"
    semi_finished = "semi_finished"

class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sku = Column(String, nullable=False, unique=True)
    name = Column(String, nullable=False)
    type = Column(Enum(ProductTypes), nullable=False)
    category_id = Column(UUID(as_uuid=True),ForeignKey("product_categories.id"), nullable=False)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    cost_price = Column(Numeric(10,2), nullable=False)
    sale_price = Column(Numeric(10,2), nullable=True)
    reorder_point = Column(Numeric(10,2), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

    category = relationship("ProductCategory")
    unit = relationship("Unit")
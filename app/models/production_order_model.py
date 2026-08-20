from sqlalchemy import Column, Enum, Numeric, ForeignKey, Date, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum
import uuid

class ProductionOrderStatus(str, enum.Enum):
    planned = "planned"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"

class ProductionOrder(Base):
    __tablename__ = "production_orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_number = Column(String, nullable=False, unique=True)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    bom_header_id = Column(UUID(as_uuid=True), ForeignKey("bom_headers.id"), nullable=False)
    planned_qty = Column(Numeric(10,2), nullable=False)
    actual_qty = Column(Numeric(10,2), nullable=True)
    status = Column(Enum(ProductionOrderStatus), nullable=False, default=ProductionOrderStatus.planned)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)

    product = relationship("Product")
    bom_header = relationship("BomHeader")
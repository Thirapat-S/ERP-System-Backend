from sqlalchemy import Column, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid

class ProductionOrderMaterial(Base):
    __tablename__ = "production_order_materials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    production_order_id = Column(UUID(as_uuid=True), ForeignKey("production_orders.id"), nullable=False)
    material_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    planned_qty = Column(Numeric(10,2), nullable=False)
    actual_qty = Column(Numeric(10,2), nullable=False)

    production_order = relationship("ProductionOrder")
    material = relationship("Product")
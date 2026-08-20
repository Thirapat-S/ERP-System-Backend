from sqlalchemy import Column, Enum, ForeignKey, String, DateTime, Numeric
from datetime import datetime, timezone
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid
import enum

class MovementType(str, enum.Enum):
    purchase_in = "purchase_in"
    production_in = "production_in"
    production_out = "production_out"
    sale_out = "sale_out"
    adjustment = "adjustment"

class StockMovement(Base):
    __tablename__ = "stock_movements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    movement_type = Column(Enum(MovementType), nullable=False)
    quantity = Column(Numeric(10,2), nullable=False)
    reference_type = Column(String, nullable=False)
    reference_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime(timezone.utc), nullable=False)

    product = relationship("Product")
    warehouse = relationship("Warehouse")
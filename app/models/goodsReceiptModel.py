from sqlalchemy import Column, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid

class GoodsReceipt(Base):
    __tablename__ = "goods_receipts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    purchase_order_id = Column(UUID(as_uuid=True), ForeignKey("purchase_orders.id"), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    received_date = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    received_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    purchase_order = relationship("PurchaseOrder")
    warehouse = relationship("Warehouse")
    receiver = relationship("User")
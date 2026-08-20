from sqlalchemy import Column, String, Enum, DateTime, ForeignKey
from datetime import datetime, timezone
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid
import enum

class PurchaseOrderStatus(str, enum.Enum):
    draft = "draft"
    ordered = "ordered"
    partially_recived = "partially_received"
    received = "received"
    cancelled = "cancelled"

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    po_number = Column(String, nullable=False, unique=True)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False)
    status = Column(Enum(PurchaseOrderStatus), nullable=False, default=PurchaseOrderStatus.draft)
    order_date = Column(DateTime(timezone=True), default=lambda: datetime(timezone.utc), nullable=False)
    expected_date = Column(DateTime(timezone=True), nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    supplier = relationship("Supplier")
    creator = relationship("User")
from sqlalchemy import Column, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid

class GoodsReceiptItem(Base):
    __tablename__ = "goods_receipt_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    goods_receipt_id = Column(UUID(as_uuid=True), ForeignKey("goods_receipts.id"), nullable=False)
    material_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    quantity_received = Column(Numeric(10,2), nullable=False)

    goods_receipt = relationship("GoodsReceipt")
    material = relationship("Product")
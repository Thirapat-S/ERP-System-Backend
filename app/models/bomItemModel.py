from sqlalchemy import Column, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid

class BomItem(Base):
    __tablename__ = "bom_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bom_header_id = Column(UUID(as_uuid=True), ForeignKey("bom_headers.id"), nullable=False)
    material_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    quantity = Column(Numeric(10,2), nullable=False)

    bom_header = relationship("BomHeader")
    material = relationship("Product")
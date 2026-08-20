from sqlalchemy import Column, String, Numeric, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid

class BomHeader(Base):
    __tablename__ = "bom_headers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    version = Column(String, nullable=False)
    output_qty = Column(Numeric(10,2), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    product = relationship("Product")
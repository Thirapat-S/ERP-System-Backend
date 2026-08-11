from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid

class District(Base):
    __tablename__ = "districts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name_th = Column(String, nullable=False)
    name_en = Column(String, nullable=False)
    province_id = Column(UUID(as_uuid=True), ForeignKey("provinces.id"), nullable=False)
    postal_code = Column(String, nullable=False)

    province = relationship("Province", back_populates="districts")
from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base
import uuid

class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    contact_info = Column(JSONB, nullable=False)
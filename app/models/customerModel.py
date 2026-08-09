from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    contact_info = Column(JSONB, nullable=False)
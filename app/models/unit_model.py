from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid

class Unit(Base):
    __tablename__ = "units"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name_th = Column(String, nullable=False)
    name_en = Column(String, nullable=False)
    symbol = Column(String, unique=True, nullable=False)
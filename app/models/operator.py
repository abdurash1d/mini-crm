from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.database.connection import Base

class Operator(Base):
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    max_load = Column(Integer, default=10)  # Maximum active contacts

    # Relationships
    contacts = relationship("Contact", back_populates="operator")
    source_weights = relationship("SourceOperatorWeight", back_populates="operator")

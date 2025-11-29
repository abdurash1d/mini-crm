from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database.connection import Base

class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String)

    # Relationships
    contacts = relationship("Contact", back_populates="source")
    operator_weights = relationship("SourceOperatorWeight", back_populates="source")

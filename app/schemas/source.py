from pydantic import BaseModel
from typing import Optional, List

class SourceOperatorWeightCreate(BaseModel):
    operator_id: int
    weight: int

class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None

class SourceCreate(SourceBase):
    operator_weights: Optional[List[SourceOperatorWeightCreate]] = []

class SourceResponse(SourceBase):
    id: int
    operator_weights: List[dict] = []  # Will contain operator-weight pairs

    class Config:
        from_attributes = True

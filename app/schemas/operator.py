from pydantic import BaseModel
from typing import Optional

class OperatorBase(BaseModel):
    name: str
    is_active: Optional[bool] = True
    max_load: Optional[int] = 10

class OperatorCreate(OperatorBase):
    pass

class OperatorUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    max_load: Optional[int] = None

class OperatorResponse(OperatorBase):
    id: int

    class Config:
        from_attributes = True

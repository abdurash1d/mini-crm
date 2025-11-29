from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ContactCreate(BaseModel):
    lead_external_id: str
    source_id: int
    message: Optional[str] = None

class ContactResponse(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

from pydantic import BaseModel
from datetime import datetime
from typing import List
from .contact import ContactResponse

class LeadResponse(BaseModel):
    id: int
    external_id: str
    created_at: datetime
    contacts: List[ContactResponse] = []

    class Config:
        from_attributes = True

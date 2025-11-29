from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.connection import get_db
from app.models import Lead
from app.schemas import LeadResponse

router = APIRouter()

@router.get("/", response_model=List[LeadResponse])
def read_leads(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get list of leads with their contacts"""
    leads = db.query(Lead).offset(skip).limit(limit).all()
    return leads

@router.get("/{lead_id}", response_model=LeadResponse)
def read_lead(lead_id: int, db: Session = Depends(get_db)):
    """Get lead by ID with all contacts"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@router.get("/by-external-id/{external_id}", response_model=LeadResponse)
def read_lead_by_external_id(external_id: str, db: Session = Depends(get_db)):
    """Get lead by external ID"""
    lead = db.query(Lead).filter(Lead.external_id == external_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

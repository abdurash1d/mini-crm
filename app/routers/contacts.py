from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.connection import get_db
from app.models import Contact, Lead, Source, Operator
from app.schemas import ContactCreate, ContactResponse
from app.services.distribution_service import DistributionService

router = APIRouter()

@router.post("/", response_model=ContactResponse)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    """Create a new contact and distribute it to an operator"""
    # Find or create lead
    lead = db.query(Lead).filter(Lead.external_id == contact.lead_external_id).first()
    if not lead:
        lead = Lead(external_id=contact.lead_external_id)
        db.add(lead)
        db.commit()
        db.refresh(lead)

    # Verify source exists
    source = db.query(Source).filter(Source.id == contact.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    # Try to distribute to an operator
    selected_operator = DistributionService.distribute_contact(db, contact.source_id)

    # Create contact
    db_contact = Contact(
        lead_id=lead.id,
        source_id=contact.source_id,
        operator_id=selected_operator.id if selected_operator else None,
        message=contact.message
    )

    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)

    return db_contact

@router.get("/", response_model=List[ContactResponse])
def read_contacts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get list of contacts"""
    contacts = db.query(Contact).offset(skip).limit(limit).all()
    return contacts

@router.get("/{contact_id}", response_model=ContactResponse)
def read_contact(contact_id: int, db: Session = Depends(get_db)):
    """Get contact by ID"""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact

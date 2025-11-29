from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.connection import get_db
from app.models import Operator
from app.schemas import OperatorCreate, OperatorResponse, OperatorUpdate

router = APIRouter()

@router.post("/", response_model=OperatorResponse)
def create_operator(operator: OperatorCreate, db: Session = Depends(get_db)):
    """Create a new operator"""
    db_operator = Operator(
        name=operator.name,
        is_active=operator.is_active,
        max_load=operator.max_load
    )
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    return db_operator

@router.get("/", response_model=List[OperatorResponse])
def read_operators(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get list of operators"""
    operators = db.query(Operator).offset(skip).limit(limit).all()
    return operators

@router.get("/{operator_id}", response_model=OperatorResponse)
def read_operator(operator_id: int, db: Session = Depends(get_db)):
    """Get operator by ID"""
    db_operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if db_operator is None:
        raise HTTPException(status_code=404, detail="Operator not found")
    return db_operator

@router.put("/{operator_id}", response_model=OperatorResponse)
def update_operator(operator_id: int, operator_update: OperatorUpdate, db: Session = Depends(get_db)):
    """Update operator"""
    db_operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if db_operator is None:
        raise HTTPException(status_code=404, detail="Operator not found")

    update_data = operator_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_operator, field, value)

    db.commit()
    db.refresh(db_operator)
    return db_operator

@router.delete("/{operator_id}")
def delete_operator(operator_id: int, db: Session = Depends(get_db)):
    """Delete operator"""
    db_operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if db_operator is None:
        raise HTTPException(status_code=404, detail="Operator not found")

    db.delete(db_operator)
    db.commit()
    return {"message": "Operator deleted successfully"}

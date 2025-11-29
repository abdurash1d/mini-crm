from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.connection import get_db
from app.models import Source, SourceOperatorWeight, Operator
from app.schemas import SourceCreate, SourceResponse, SourceOperatorWeightCreate

router = APIRouter()

@router.post("/", response_model=SourceResponse)
def create_source(source: SourceCreate, db: Session = Depends(get_db)):
    """Create a new source with operator weights"""
    # Check if source name already exists
    existing_source = db.query(Source).filter(Source.name == source.name).first()
    if existing_source:
        raise HTTPException(status_code=400, detail="Source with this name already exists")

    # Create source
    db_source = Source(
        name=source.name,
        description=source.description
    )
    db.add(db_source)
    db.commit()
    db.refresh(db_source)

    # Create operator weights if provided
    if source.operator_weights:
        for weight_data in source.operator_weights:
            # Verify operator exists
            operator = db.query(Operator).filter(Operator.id == weight_data.operator_id).first()
            if not operator:
                raise HTTPException(status_code=404, detail=f"Operator {weight_data.operator_id} not found")

            # Check if weight already exists for this source-operator pair
            existing_weight = db.query(SourceOperatorWeight).filter(
                SourceOperatorWeight.source_id == db_source.id,
                SourceOperatorWeight.operator_id == weight_data.operator_id
            ).first()

            if existing_weight:
                existing_weight.weight = weight_data.weight
            else:
                db_weight = SourceOperatorWeight(
                    source_id=db_source.id,
                    operator_id=weight_data.operator_id,
                    weight=weight_data.weight
                )
                db.add(db_weight)

        db.commit()

    return get_source_with_weights(db_source.id, db)

@router.get("/", response_model=List[SourceResponse])
def read_sources(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get list of sources"""
    sources = db.query(Source).offset(skip).limit(limit).all()
    return [get_source_with_weights(source.id, db) for source in sources]

@router.get("/{source_id}", response_model=SourceResponse)
def read_source(source_id: int, db: Session = Depends(get_db)):
    """Get source by ID"""
    return get_source_with_weights(source_id, db)

@router.put("/{source_id}/weights")
def update_source_weights(
    source_id: int,
    weights: List[SourceOperatorWeightCreate],
    db: Session = Depends(get_db)
):
    """Update operator weights for a source"""
    # Verify source exists
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    # Remove existing weights
    db.query(SourceOperatorWeight).filter(SourceOperatorWeight.source_id == source_id).delete()

    # Add new weights
    for weight_data in weights:
        # Verify operator exists
        operator = db.query(Operator).filter(Operator.id == weight_data.operator_id).first()
        if not operator:
            raise HTTPException(status_code=404, detail=f"Operator {weight_data.operator_id} not found")

        db_weight = SourceOperatorWeight(
            source_id=source_id,
            operator_id=weight_data.operator_id,
            weight=weight_data.weight
        )
        db.add(db_weight)

    db.commit()
    return {"message": "Weights updated successfully"}

def get_source_with_weights(source_id: int, db: Session) -> SourceResponse:
    """Helper function to get source with operator weights"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    # Get operator weights
    weights = (
        db.query(SourceOperatorWeight, Operator.name)
        .join(Operator, SourceOperatorWeight.operator_id == Operator.id)
        .filter(SourceOperatorWeight.source_id == source_id)
        .all()
    )

    operator_weights = [
        {"operator_id": w.SourceOperatorWeight.operator_id, "operator_name": w.name, "weight": w.SourceOperatorWeight.weight}
        for w in weights
    ]

    return SourceResponse(
        id=source.id,
        name=source.name,
        description=source.description,
        operator_weights=operator_weights
    )

import random
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Operator, SourceOperatorWeight, Contact

class DistributionService:
    @staticmethod
    def get_available_operators_for_source(db: Session, source_id: int) -> List[tuple[Operator, int]]:
        """
        Get operators available for a source with their weights.
        Filters out inactive operators and those who have reached their load limit.
        """
        # Get operators with their weights for this source
        operators_with_weights = (
            db.query(Operator, SourceOperatorWeight.weight)
            .join(SourceOperatorWeight, Operator.id == SourceOperatorWeight.operator_id)
            .filter(
                SourceOperatorWeight.source_id == source_id,
                Operator.is_active == True,
                SourceOperatorWeight.weight > 0
            )
            .all()
        )

        available_operators = []

        for operator, weight in operators_with_weights:
            # Check current load
            current_load = (
                db.query(func.count(Contact.id))
                .filter(Contact.operator_id == operator.id)
                .scalar()
            )

            # If operator hasn't reached max load, include them
            if current_load < operator.max_load:
                available_operators.append((operator, weight))

        return available_operators

    @staticmethod
    def select_operator_weighted_random(available_operators: List[tuple[Operator, int]]) -> Optional[Operator]:
        """
        Select an operator using weighted random selection.
        Returns None if no operators are available.
        """
        if not available_operators:
            return None

        # Create weighted list
        operators = []
        weights = []

        for operator, weight in available_operators:
            operators.append(operator)
            weights.append(weight)

        # Use random.choices for weighted selection
        selected_operator = random.choices(operators, weights=weights, k=1)[0]
        return selected_operator

    @staticmethod
    def distribute_contact(db: Session, source_id: int) -> Optional[Operator]:
        """
        Main method to distribute a contact to an available operator for the given source.
        """
        available_operators = DistributionService.get_available_operators_for_source(db, source_id)
        return DistributionService.select_operator_weighted_random(available_operators)

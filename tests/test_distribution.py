import pytest
from app.models import Operator, Source, SourceOperatorWeight, Contact
from app.services.distribution_service import DistributionService

def test_get_available_operators_for_source(db_session):
    """Test getting available operators for a source"""
    # Create operators
    op1 = Operator(name="Operator 1", is_active=True, max_load=5)
    op2 = Operator(name="Operator 2", is_active=True, max_load=3)
    op3 = Operator(name="Operator 3", is_active=False, max_load=5)  # Inactive
    db_session.add_all([op1, op2, op3])
    db_session.commit()

    # Create source
    source = Source(name="Test Source")
    db_session.add(source)
    db_session.commit()

    # Create weights
    weight1 = SourceOperatorWeight(source_id=source.id, operator_id=op1.id, weight=10)
    weight2 = SourceOperatorWeight(source_id=source.id, operator_id=op2.id, weight=5)
    weight3 = SourceOperatorWeight(source_id=source.id, operator_id=op3.id, weight=15)  # Inactive operator
    db_session.add_all([weight1, weight2, weight3])
    db_session.commit()

    # Test available operators
    available = DistributionService.get_available_operators_for_source(db_session, source.id)

    # Should return op1 and op2 (op3 is inactive)
    assert len(available) == 2
    operator_ids = [op.id for op, _ in available]
    assert op1.id in operator_ids
    assert op2.id in operator_ids
    assert op3.id not in operator_ids

def test_operator_load_limit(db_session):
    """Test that operators at max load are not available"""
    # Create operator with low load limit
    op = Operator(name="Busy Operator", is_active=True, max_load=1)
    db_session.add(op)
    db_session.commit()

    # Create source
    source = Source(name="Test Source")
    db_session.add(source)
    db_session.commit()

    # Create weight
    weight = SourceOperatorWeight(source_id=source.id, operator_id=op.id, weight=10)
    db_session.add(weight)
    db_session.commit()

    # Create a contact to reach the load limit
    contact = Contact(lead_id=1, source_id=source.id, operator_id=op.id)  # Assuming lead exists
    db_session.add(contact)
    db_session.commit()

    # Operator should not be available
    available = DistributionService.get_available_operators_for_source(db_session, source.id)
    assert len(available) == 0

def test_weighted_random_selection(db_session):
    """Test weighted random operator selection"""
    # Create operators
    op1 = Operator(name="Operator 1", is_active=True, max_load=10)
    op2 = Operator(name="Operator 2", is_active=True, max_load=10)
    db_session.add_all([op1, op2])
    db_session.commit()

    # Create source
    source = Source(name="Test Source")
    db_session.add(source)
    db_session.commit()

    # Create weights (op1 has much higher weight)
    weight1 = SourceOperatorWeight(source_id=source.id, operator_id=op1.id, weight=90)
    weight2 = SourceOperatorWeight(source_id=source.id, operator_id=op2.id, weight=10)
    db_session.add_all([weight1, weight2])
    db_session.commit()

    available = [(op1, 90), (op2, 10)]

    # Test selection (run multiple times to check distribution tendency)
    selections = []
    for _ in range(100):
        selected = DistributionService.select_operator_weighted_random(available)
        selections.append(selected.id)

    # op1 should be selected much more frequently
    op1_count = selections.count(op1.id)
    op2_count = selections.count(op2.id)

    assert op1_count > op2_count  # op1 should be selected more often
    assert op1_count + op2_count == 100

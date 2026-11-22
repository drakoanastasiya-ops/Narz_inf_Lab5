import pytest
from src.manager import Manager
from src.models import Parameters, ApartmentSettlement


def test_create_apartment_settlement():
    parameters = Parameters()
    manager = Manager(parameters)

    settlement_with_bills = manager.create_apartment_settlement('apart-polanka', 2025, 1)

    assert settlement_with_bills is not None
    assert isinstance(settlement_with_bills, ApartmentSettlement)
    assert settlement_with_bills.apartment == 'apart-polanka'
    assert settlement_with_bills.year == 2025
    assert settlement_with_bills.month == 1
   
    assert settlement_with_bills.total_bills_pln == 910.0
    assert settlement_with_bills.total_rent_pln >= 0.0
    assert isinstance(settlement_with_bills.total_due_pln, float)

    settlement_no_bills = manager.create_apartment_settlement('apart-polanka', 2025, 5)

    assert settlement_no_bills is not None
    assert isinstance(settlement_no_bills, ApartmentSettlement)
    assert settlement_no_bills.apartment == 'apart-polanka'
    assert settlement_no_bills.year == 2025
    assert settlement_no_bills.month == 5
    assert settlement_no_bills.total_bills_pln == 0.0
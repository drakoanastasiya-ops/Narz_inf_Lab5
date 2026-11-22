import pytest
from src.manager import Manager
from src.models import Parameters, TenantSettlement


def test_create_tenant_settlements():
    parameters = Parameters()
    manager = Manager(parameters)
    tenant_settlements = manager.create_tenant_settlements('apart-polanka', 2025, 1)

    assert isinstance(tenant_settlements, list)
    assert len(tenant_settlements) == 3
    
    for settlement in tenant_settlements:
        assert isinstance(settlement, TenantSettlement)
        assert settlement.apartment_settlement == 'apart-polanka'
        assert settlement.month == 1
        assert settlement.year == 2025
        assert settlement.rent_pln > 0.0
        assert isinstance(settlement.bills_pln, float)
        assert isinstance(settlement.total_due_pln, float)
        assert isinstance(settlement.balance_pln, float)

    original_tenants = manager.tenants.copy()
    try:
        manager.tenants = {
            k: v for k, v in original_tenants.items() if k == "tenant-1"
        }
        single_tenant_settlements = manager.create_tenant_settlements("apart-polanka", 2025, 1)
        assert len(single_tenant_settlements) == 1
        assert single_tenant_settlements[0].tenant == "tenant-1"
        assert single_tenant_settlements[0].bills_pln == 910.0

        manager.tenants = {}
        no_tenant_settlements = manager.create_tenant_settlements("apart-polanka", 2025, 1)
        assert isinstance(no_tenant_settlements, list)
        assert len(no_tenant_settlements) == 0
    finally:
        manager.tenants = original_tenants
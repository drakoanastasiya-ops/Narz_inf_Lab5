from src.models import Apartment, Bill, Parameters, Tenant, Transfer, ApartmentSettlement, TenantSettlement


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True


    def get_apartment_costs(
        self,
        apartment_key: str,
        year: int | None = None,
        month: int | None = None,
    ) -> float | None:
        if apartment_key not in self.apartments:
            return None

        if month is not None and (month < 1 or month > 12):
            raise ValueError(f"Invalid month: {month}. Month must be between 1 and 12.")

        total_costs = 0.0
        for bill in self.bills:
            if bill.apartment != apartment_key:
                continue
            if year is not None and bill.settlement_year != year:
                continue
            if month is not None and bill.settlement_month != month:
                continue
            total_costs += float(bill.amount_pln)

        return float(total_costs)

    def _get_apartment_transfers_sum(
            self,
            apartment_key: str,
            year: int,
            month: int,
        ) -> float:
            apartment_tenant_ids = {
                tenant_id
                for tenant_id, tenant in self.tenants.items()
                if tenant.apartment == apartment_key
            }
            total_transfers = 0.0
            for transfer in self.transfers:
                if transfer.tenant not in apartment_tenant_ids:
                    continue
                if transfer.settlement_year == year and transfer.settlement_month == month:
                    total_transfers += float(transfer.amount_pln)
            return float(total_transfers)

    def _get_apartment_transfers_sum(
            self,
            apartment_key: str,
            year: int,
            month: int,
        ) -> float:
            apartment_tenant_ids = {
                tenant_id
                for tenant_id, tenant in self.tenants.items()
                if tenant.apartment == apartment_key
            }
            total_transfers = 0.0
            for transfer in self.transfers:
                if transfer.tenant not in apartment_tenant_ids:
                    continue
                if transfer.settlement_year == year and transfer.settlement_month == month:
                    total_transfers += float(transfer.amount_pln)
            return float(total_transfers)

    def create_apartment_settlement(
        self,
        apartment_key: str,
        year: int,
        month: int,
    ) -> ApartmentSettlement:
        if apartment_key not in self.apartments:
            raise ValueError(f"Apartment with key '{apartment_key}' does not exist.")

        if month < 1 or month > 12:
            raise ValueError(f"Invalid month: {month}")

        total_bills = self.get_apartment_costs(apartment_key, year=year, month=month) or 0.0
        total_transfers = self._get_apartment_transfers_sum(apartment_key, year=year, month=month)

        total_rent = float(
            sum(
                tenant.rent_pln
                for tenant in self.tenants.values()
                if tenant.apartment == apartment_key
            )
        )

        balance = float(total_transfers - total_bills)

        return ApartmentSettlement(
            apartment=apartment_key,
            month=month,
            year=year,
            total_rent_pln=total_rent,
            total_bills_pln=float(total_bills),
            total_due_pln=balance,
        )

    def create_tenant_settlements(
        self,
        apartment_key: str,
        year: int,
        month: int,
    ) -> list[TenantSettlement]:
        if apartment_key not in self.apartments:
            raise ValueError(f"Apartment with key '{apartment_key}' does not exist.")

        if month < 1 or month > 12:
            raise ValueError(f"Invalid month: {month}")

        apartment_tenants = [
            (tenant_id, tenant)
            for tenant_id, tenant in self.tenants.items()
            if tenant.apartment == apartment_key
        ]

        if not apartment_tenants:
            return []

        total_bills = self.get_apartment_costs(apartment_key, year=year, month=month) or 0.0
        bills_share_per_tenant = float(total_bills / len(apartment_tenants))

        settlements: list[TenantSettlement] = []
        for tenant_id, tenant in apartment_tenants:
            rent_share = float(tenant.rent_pln)
            total_due = float(rent_share + bills_share_per_tenant)
            balance = float(-bills_share_per_tenant)

            settlements.append(
                TenantSettlement(
                    tenant=tenant_id,
                    apartment_settlement=apartment_key,
                    month=month,
                    year=year,
                    rent_pln=tenant.rent_pln,
                    bills_pln=bills_share_per_tenant,
                    total_due_pln=total_due,
                    balance_pln=balance,
                )
            )

        return settlements
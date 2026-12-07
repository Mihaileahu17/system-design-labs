"""IdentityService and AccountService (section 3.3). STUBS."""

from uuid import UUID

from ..core.security import Principal
from ..schemas.accounts import Account, AccountUpdate, Beneficiary, BeneficiaryIn, BeneficiaryList, CodeSent, DeviceIn, Tokens
from ._stub import stub


class IdentityService:
    """SMS code (max 3 per hour per phone, valid 5 min), access token 15 min, refresh token 30 days."""

    def send_code(self, phone: str) -> CodeSent:
        raise stub("sendSignInCode")

    def exchange_code(self, phone: str, code: str, role: str | None) -> Tokens:
        raise stub("createTokens")

    def refresh(self, refresh_token: str) -> Tokens:
        raise stub("refreshTokens")


class AccountService:
    def get(self, me: Principal) -> Account:
        raise stub("getMyAccount")

    def update(self, me: Principal, body: AccountUpdate) -> Account:
        raise stub("updateMyAccount")

    def register_device(self, me: Principal, body: DeviceIn) -> None:
        raise stub("registerDevice")


class BeneficiaryService:
    """A Client sees only their own Beneficiaries; another Client's ID answers 404."""

    def list(self, me: Principal) -> BeneficiaryList:
        raise stub("listBeneficiaries")

    def create(self, me: Principal, body: BeneficiaryIn) -> Beneficiary:
        raise stub("createBeneficiary")

    def delete(self, me: Principal, beneficiary_id: UUID) -> None:
        """Past requests keep a snapshot of first name and age (FR-18)."""
        raise stub("deleteBeneficiary")

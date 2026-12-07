"""The signed-in account, its devices and (for Clients) its Beneficiaries."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Response, status

from ...core.security import ClientPrincipal, CurrentPrincipal, ParticipantPrincipal
from ...schemas.accounts import Account, AccountUpdate, Beneficiary, BeneficiaryIn, BeneficiaryList, DeviceIn
from ...services.accounts import AccountService, BeneficiaryService
from ..params import IdempotencyKey
from ..responses import AUTHED, errors

router = APIRouter(prefix="/me", tags=["Account"])
Accounts = Annotated[AccountService, Depends()]
Beneficiaries = Annotated[BeneficiaryService, Depends()]


@router.get("", operation_id="getMyAccount", response_model=Account, summary="The signed-in account", responses=errors(401))
def get_my_account(me: CurrentPrincipal, accounts: Accounts) -> Account:
    return accounts.get(me)


@router.patch("", operation_id="updateMyAccount", response_model=Account, summary="Change display name and language", responses=errors(400, 401))
def update_my_account(me: CurrentPrincipal, body: AccountUpdate, accounts: Accounts) -> Account:
    return accounts.update(me, body)


@router.put(
    "/device", operation_id="registerDevice", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
    summary="Register or refresh this installation's push token",
    description="Called at every app start; the Worker sends push notifications to the latest token (section 3.6).",
    responses=errors(*AUTHED),
)
def register_device(me: ParticipantPrincipal, body: DeviceIn, accounts: Accounts) -> None:
    accounts.register_device(me, body)


@router.get("/beneficiaries", operation_id="listBeneficiaries", response_model=BeneficiaryList, tags=["Beneficiaries"],
            summary="The Client's Beneficiaries", responses=errors(401, 403))
def list_beneficiaries(me: ClientPrincipal, beneficiaries: Beneficiaries) -> BeneficiaryList:
    return beneficiaries.list(me)


@router.post(
    "/beneficiaries", operation_id="createBeneficiary", status_code=status.HTTP_201_CREATED, response_model=Beneficiary, tags=["Beneficiaries"],
    summary="Add a Beneficiary (FR-1)",
    responses=errors(*AUTHED, 422, overrides={422: ("Age outside the category, or 10 Beneficiaries already", "age_not_in_category", "A babysitter is for children aged 0-12")}),
)
def create_beneficiary(me: ClientPrincipal, body: BeneficiaryIn, key: IdempotencyKey, beneficiaries: Beneficiaries) -> Beneficiary:
    return beneficiaries.create(me, body)


@router.delete(
    "/beneficiaries/{beneficiaryId}", operation_id="deleteBeneficiary", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
    tags=["Beneficiaries"], summary="Delete a Beneficiary (FR-18)",
    description="Past requests keep only the first name and age from the moment of the request. 404 for another Client's Beneficiary.",
    responses=errors(400, 401, 403, 404),
)
def delete_beneficiary(me: ClientPrincipal, beneficiary_id: Annotated[UUID, Path(alias="beneficiaryId")], beneficiaries: Beneficiaries) -> None:
    beneficiaries.delete(me, beneficiary_id)

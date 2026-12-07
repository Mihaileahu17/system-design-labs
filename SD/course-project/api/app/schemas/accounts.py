"""Authentication, the account, devices and Beneficiaries."""

from datetime import datetime
from uuid import UUID

from pydantic import Field

from .base import CODE_PATTERN, PHONE_PATTERN, ApiModel, InputModel
from .enums import Category, Platform, Role


class CodeRequest(InputModel):
    phone: str = Field(pattern=PHONE_PATTERN, examples=["+37369123456"])


class CodeSent(ApiModel):
    expires_in_seconds: int = Field(examples=[300], description="The code is valid for 5 minutes")
    resend_after_seconds: int = Field(examples=[60])


class TokenRequest(InputModel):
    phone: str = Field(pattern=PHONE_PATTERN, examples=["+37369123456"])
    code: str = Field(pattern=CODE_PATTERN, examples=["482913"])
    role: Role | None = Field(
        default=None,
        description="Only for a new phone number: `client` or `provider`. Ignored for an existing account. `admin` is never accepted",
        examples=["client"],
    )


class RefreshRequest(InputModel):
    refresh_token: str = Field(min_length=20, max_length=200, examples=["rt_9f0c2b6e4d1a4f3c8e7b5a2d1c0f9e8d"])


class Account(ApiModel):
    account_id: UUID
    role: Role
    phone: str = Field(examples=["+37369123456"])
    display_name: str | None = Field(description="null until the profile is completed", examples=["Elena"])
    locale: str = Field(examples=["ro"], description="`ro` or `ru`")
    created_at: datetime


class Tokens(ApiModel):
    access_token: str = Field(examples=["eyJhbGciOiJFUzI1NiJ9.example"])
    expires_in_seconds: int = Field(examples=[900])
    refresh_token: str = Field(examples=["rt_9f0c2b6e4d1a4f3c8e7b5a2d1c0f9e8d"])
    account: Account


class AccountUpdate(InputModel):
    display_name: str = Field(min_length=1, max_length=40, examples=["Elena"])
    locale: str = Field(pattern=r"^(ro|ru)$", examples=["ro"])


class DeviceIn(InputModel):
    platform: Platform
    push_token: str = Field(min_length=20, max_length=4096, description="FCM registration token of this installation")


class BeneficiaryIn(InputModel):
    first_name: str = Field(min_length=1, max_length=40, examples=["Matei"])
    age_years: int = Field(ge=0, le=120, examples=[6], description="babysitter: 0-12; elder_carer: 60+; tutor: 6+")
    category: Category = Field(examples=["babysitter"])
    needs: str = Field(default="", max_length=500, description="Short text. Do not enter diagnoses", examples=["Alergic la arahide"])


class Beneficiary(ApiModel):
    beneficiary_id: UUID
    first_name: str = Field(examples=["Matei"])
    age_years: int = Field(examples=[6])
    category: Category
    needs: str = Field(examples=["Alergic la arahide"])
    created_at: datetime


class BeneficiaryList(ApiModel):
    beneficiaries: list[Beneficiary] = Field(description="At most 10 per Client; no pagination")

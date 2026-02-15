"""Common reusable schema components."""

from typing import Optional

from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    """Contact information extracted from text."""

    email: Optional[str] = Field(default=None, description="Email address")
    phone: Optional[str] = Field(default=None, description="Phone number")
    website: Optional[str] = Field(default=None, description="Website URL")


class Address(BaseModel):
    """Physical address extracted from text."""

    street: Optional[str] = Field(default=None, description="Street address")
    city: Optional[str] = Field(default=None, description="City name")
    state: Optional[str] = Field(default=None, description="State or province")
    postal_code: Optional[str] = Field(default=None, description="ZIP or postal code")
    country: Optional[str] = Field(default=None, description="Country name")


class MonetaryAmount(BaseModel):
    """A monetary value with currency."""

    amount: float = Field(description="Numeric amount")
    currency: str = Field(default="USD", description="ISO 4217 currency code")

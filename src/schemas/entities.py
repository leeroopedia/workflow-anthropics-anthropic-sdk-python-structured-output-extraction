"""Entity extraction schemas."""

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Person(BaseModel):
    """A person entity extracted from text."""

    name: str = Field(description="Full name of the person")
    role: Optional[str] = Field(default=None, description="Role or title")
    organization: Optional[str] = Field(
        default=None, description="Associated organization"
    )


class Organization(BaseModel):
    """An organization entity extracted from text."""

    name: str = Field(description="Name of the organization")
    industry: Optional[str] = Field(default=None, description="Industry sector")
    location: Optional[str] = Field(default=None, description="Headquarters location")


class EntityExtraction(BaseModel):
    """Complete entity extraction result from a text passage."""

    people: List[Person] = Field(
        default_factory=list, description="People mentioned in the text"
    )
    organizations: List[Organization] = Field(
        default_factory=list, description="Organizations mentioned in the text"
    )
    locations: List[str] = Field(
        default_factory=list, description="Location names mentioned in the text"
    )
    dates: List[str] = Field(
        default_factory=list, description="Date references mentioned in the text"
    )

#!/usr/bin/env python3
"""Entity extraction example.

Demonstrates extracting multiple entity types (people, organizations,
locations, dates) from a text passage using nested Pydantic models.
"""

import anthropic
import pydantic
from typing import List, Optional


class Person(pydantic.BaseModel):
    name: str
    role: Optional[str] = None
    organization: Optional[str] = None


class Organization(pydantic.BaseModel):
    name: str
    industry: Optional[str] = None
    location: Optional[str] = None


class EntityExtraction(pydantic.BaseModel):
    people: List[Person] = []
    organizations: List[Organization] = []
    locations: List[str] = []
    dates: List[str] = []


def main() -> None:
    client = anthropic.Anthropic()

    text = """
    On January 15, 2025, Sarah Chen, the CTO of Nexus Technologies based in
    San Francisco, announced a partnership with Dr. James Wright from the
    European AI Research Institute in Berlin. The collaboration aims to develop
    new machine learning frameworks by Q3 2025.
    """

    parsed_message = client.messages.parse(
        model="claude-sonnet-4-5",
        messages=[
            {
                "role": "user",
                "content": f"Extract all entities from this text:\n\n{text}",
            }
        ],
        max_tokens=1024,
        output_format=EntityExtraction,
    )

    result = parsed_message.parsed_output
    print("People:")
    for person in result.people:
        print(f"  - {person.name} ({person.role or 'N/A'} at {person.organization or 'N/A'})")

    print("\nOrganizations:")
    for org in result.organizations:
        print(f"  - {org.name} ({org.industry or 'N/A'}, {org.location or 'N/A'})")

    print(f"\nLocations: {', '.join(result.locations)}")
    print(f"Dates: {', '.join(result.dates)}")


if __name__ == "__main__":
    main()

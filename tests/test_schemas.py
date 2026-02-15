"""Tests for Pydantic schema definitions.

These tests validate the schema models independently of the Anthropic API,
ensuring that Pydantic validation rules work correctly.
"""

import pytest
from pydantic import ValidationError

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.schemas.orders import Order, OrderLineItem, OrderExtraction
from src.schemas.entities import Person, Organization, EntityExtraction
from src.schemas.classification import SentimentLabel, SentimentAnalysis
from src.schemas.common import ContactInfo, Address, MonetaryAmount


class TestOrder:
    def test_valid_order(self) -> None:
        order = Order(product_name="Green Tea", price=5.50, quantity=2)
        assert order.product_name == "Green Tea"
        assert order.price == 5.50
        assert order.quantity == 2

    def test_order_json_roundtrip(self) -> None:
        order = Order(product_name="Coffee", price=12.0, quantity=1)
        data = order.model_dump()
        restored = Order(**data)
        assert restored == order

    def test_order_missing_field(self) -> None:
        with pytest.raises(ValidationError):
            Order(product_name="Tea", price=5.0)  # type: ignore[call-arg]


class TestOrderExtraction:
    def test_multi_item_order(self) -> None:
        extraction = OrderExtraction(
            customer_name="Alice",
            items=[
                OrderLineItem(product_name="Tea", price=5.0, quantity=2),
                OrderLineItem(product_name="Coffee", price=12.0, quantity=1),
            ],
            total_amount=22.0,
        )
        assert len(extraction.items) == 2
        assert extraction.customer_name == "Alice"

    def test_minimal_order_extraction(self) -> None:
        extraction = OrderExtraction(
            items=[OrderLineItem(product_name="Widget", price=9.99, quantity=1)]
        )
        assert extraction.customer_name is None
        assert extraction.shipping_address is None


class TestEntityExtraction:
    def test_full_extraction(self) -> None:
        result = EntityExtraction(
            people=[Person(name="Alice", role="CTO", organization="Acme")],
            organizations=[Organization(name="Acme", industry="Tech")],
            locations=["San Francisco"],
            dates=["2025-01-15"],
        )
        assert len(result.people) == 1
        assert result.people[0].name == "Alice"
        assert result.locations == ["San Francisco"]

    def test_empty_extraction(self) -> None:
        result = EntityExtraction()
        assert result.people == []
        assert result.organizations == []
        assert result.locations == []


class TestSentimentAnalysis:
    def test_valid_sentiment(self) -> None:
        analysis = SentimentAnalysis(
            sentiment=SentimentLabel.POSITIVE,
            confidence=0.95,
            reasoning="Very positive language",
        )
        assert analysis.sentiment == SentimentLabel.POSITIVE
        assert analysis.confidence == 0.95

    def test_confidence_bounds(self) -> None:
        with pytest.raises(ValidationError):
            SentimentAnalysis(
                sentiment=SentimentLabel.NEUTRAL,
                confidence=1.5,  # Out of bounds
                reasoning="test",
            )

    def test_confidence_lower_bound(self) -> None:
        with pytest.raises(ValidationError):
            SentimentAnalysis(
                sentiment=SentimentLabel.NEUTRAL,
                confidence=-0.1,  # Out of bounds
                reasoning="test",
            )


class TestCommon:
    def test_monetary_amount(self) -> None:
        amount = MonetaryAmount(amount=19.99)
        assert amount.currency == "USD"  # default

    def test_address_optional_fields(self) -> None:
        addr = Address(city="New York")
        assert addr.city == "New York"
        assert addr.street is None

    def test_contact_info(self) -> None:
        contact = ContactInfo(email="test@example.com")
        assert contact.phone is None

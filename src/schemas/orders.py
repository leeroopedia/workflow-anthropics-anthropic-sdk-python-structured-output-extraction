"""Order extraction schemas."""

from typing import List, Optional

from pydantic import BaseModel, Field


class OrderLineItem(BaseModel):
    """A single item in an order."""

    product_name: str = Field(description="Name of the product")
    price: float = Field(description="Unit price of the product")
    quantity: int = Field(default=1, description="Quantity ordered")


class Order(BaseModel):
    """A simple order extracted from text.

    This is the basic schema matching the Anthropic SDK example.
    """

    product_name: str = Field(description="Name of the product")
    price: float = Field(description="Unit price of the product")
    quantity: int = Field(description="Quantity ordered")


class OrderExtraction(BaseModel):
    """A complete order extraction with multiple items and metadata."""

    customer_name: Optional[str] = Field(
        default=None, description="Name of the customer"
    )
    items: List[OrderLineItem] = Field(description="List of ordered items")
    shipping_address: Optional[str] = Field(
        default=None, description="Shipping address if mentioned"
    )
    total_amount: Optional[float] = Field(
        default=None, description="Total order amount if mentioned"
    )
    notes: Optional[str] = Field(
        default=None, description="Any special instructions or notes"
    )

#!/usr/bin/env python3
"""Basic order extraction example.

Demonstrates the simplest use of structured output extraction: defining a
Pydantic model and using messages.parse() to extract typed data from text.

This mirrors the example from the Anthropic SDK documentation.
"""

import anthropic
import pydantic


class Order(pydantic.BaseModel):
    product_name: str
    price: float
    quantity: int


def main() -> None:
    client = anthropic.Anthropic()

    prompt = """
    Extract the product name, price, and quantity from this customer message:
    "Hi, I'd like to order 2 packs of Green Tea for 5.50 dollars each."
    """

    parsed_message = client.messages.parse(
        model="claude-sonnet-4-5",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
        output_format=Order,
    )

    order = parsed_message.parsed_output
    print(f"Product: {order.product_name}")
    print(f"Price:   ${order.price:.2f}")
    print(f"Qty:     {order.quantity}")
    print(f"\nFull object: {order}")


if __name__ == "__main__":
    main()

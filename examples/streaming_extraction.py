#!/usr/bin/env python3
"""Streaming structured output example.

Demonstrates real-time parsing with partial snapshots during streaming.
Each snapshot shows the incrementally populated fields as Claude generates output.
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

    with client.messages.stream(
        model="claude-sonnet-4-5",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
        output_format=Order,
    ) as stream:
        for event in stream:
            if event.type == "text":
                snapshot = event.parsed_snapshot()
                print(f"Partial snapshot: {snapshot}")

        final_message = stream.get_final_message()
        print(f"\nFinal parsed order: {final_message.parsed_output}")


if __name__ == "__main__":
    main()

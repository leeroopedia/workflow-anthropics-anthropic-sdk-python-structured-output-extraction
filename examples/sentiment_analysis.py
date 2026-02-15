#!/usr/bin/env python3
"""Sentiment analysis example.

Demonstrates using structured output for text classification tasks,
extracting a sentiment label, confidence score, and reasoning.
"""

from enum import Enum

import anthropic
import pydantic


class SentimentLabel(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class SentimentAnalysis(pydantic.BaseModel):
    sentiment: SentimentLabel
    confidence: float = pydantic.Field(ge=0.0, le=1.0)
    reasoning: str


def main() -> None:
    client = anthropic.Anthropic()

    reviews = [
        "This product exceeded my expectations! Fast shipping and great quality.",
        "The item arrived damaged and customer support was unhelpful.",
        "It works as described. Nothing special, but gets the job done.",
        "Love the design but the battery life is disappointing.",
    ]

    for review in reviews:
        parsed_message = client.messages.parse(
            model="claude-sonnet-4-5",
            messages=[
                {
                    "role": "user",
                    "content": f"Analyze the sentiment of this review:\n\n{review}",
                }
            ],
            max_tokens=512,
            output_format=SentimentAnalysis,
        )

        result = parsed_message.parsed_output
        print(f"Review: {review[:60]}...")
        print(f"  Sentiment:  {result.sentiment.value}")
        print(f"  Confidence: {result.confidence:.0%}")
        print(f"  Reasoning:  {result.reasoning}")
        print()


if __name__ == "__main__":
    main()

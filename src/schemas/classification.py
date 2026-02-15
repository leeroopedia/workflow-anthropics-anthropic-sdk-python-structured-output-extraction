"""Text classification schemas."""

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class SentimentLabel(str, Enum):
    """Possible sentiment labels."""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class SentimentAnalysis(BaseModel):
    """Sentiment analysis result."""

    sentiment: SentimentLabel = Field(description="Overall sentiment of the text")
    confidence: float = Field(
        description="Confidence score between 0 and 1", ge=0.0, le=1.0
    )
    reasoning: str = Field(description="Brief explanation of the sentiment assessment")


class TextClassification(BaseModel):
    """General text classification result."""

    primary_category: str = Field(description="Primary category label")
    secondary_categories: List[str] = Field(
        default_factory=list, description="Additional applicable categories"
    )
    confidence: float = Field(
        description="Confidence score between 0 and 1", ge=0.0, le=1.0
    )
    summary: Optional[str] = Field(
        default=None, description="Brief summary of the classification reasoning"
    )

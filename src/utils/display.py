"""Display utilities for extraction results."""

import json
from typing import Any

from pydantic import BaseModel


def format_extraction_result(result: BaseModel, indent: int = 2) -> str:
    """Format a Pydantic model as a readable JSON string.

    Args:
        result: A Pydantic BaseModel instance to format.
        indent: Number of spaces for JSON indentation.

    Returns:
        A formatted JSON string representation of the model.
    """
    return json.dumps(result.model_dump(), indent=indent, default=str)


def print_extraction_result(result: BaseModel, title: str = "Extraction Result") -> None:
    """Print a formatted extraction result to stdout.

    Args:
        result: A Pydantic BaseModel instance to display.
        title: Header title for the output.
    """
    print(f"\n{'=' * 50}")
    print(f"  {title}")
    print(f"{'=' * 50}")
    print(format_extraction_result(result))
    print(f"{'=' * 50}\n")

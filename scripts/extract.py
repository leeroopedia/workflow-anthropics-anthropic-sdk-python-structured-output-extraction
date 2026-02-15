#!/usr/bin/env python3
"""
Extract structured data from text using Claude's structured output API.

Usage:
    python scripts/extract.py --text "I'd like to order 2 packs of Green Tea for 5.50 each."
    python scripts/extract.py --text "..." --schema order
    python scripts/extract.py --text "..." --schema entity
    python scripts/extract.py --text "..." --schema sentiment
    python scripts/extract.py --file input.txt --schema order
    python scripts/extract.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.extraction.parser import StructuredExtractor
from src.schemas.classification import SentimentAnalysis
from src.schemas.entities import EntityExtraction
from src.schemas.orders import Order, OrderExtraction
from src.utils.display import print_extraction_result

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

SCHEMA_MAP = {
    "order": Order,
    "order_detailed": OrderExtraction,
    "entity": EntityExtraction,
    "sentiment": SentimentAnalysis,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--text",
        type=str,
        help="Text to extract data from (inline).",
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a text file to extract data from.",
    )
    parser.add_argument(
        "--schema",
        type=str,
        choices=list(SCHEMA_MAP.keys()),
        default="order",
        help="Output schema to use (default: order).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="claude-sonnet-4-5",
        help="Claude model to use (default: claude-sonnet-4-5).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=1024,
        help="Maximum tokens for the response (default: 1024).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    if args.text:
        text = args.text
    elif args.file:
        text = Path(args.file).read_text()
    else:
        parser.error("Either --text or --file must be provided.")
        return

    schema_cls = SCHEMA_MAP[args.schema]
    logger.info("Using schema: %s", schema_cls.__name__)
    logger.info("Using model: %s", args.model)

    extractor = StructuredExtractor(
        output_schema=schema_cls,
        model=args.model,
        max_tokens=args.max_tokens,
    )

    result = extractor.extract(text)
    print_extraction_result(result, title=f"{schema_cls.__name__} Extraction")


if __name__ == "__main__":
    main()

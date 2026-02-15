#!/usr/bin/env python3
"""
Extract structured data with real-time streaming output.

Shows partial results as Claude generates them, useful for building
progressive UIs or monitoring long extractions.

Usage:
    python scripts/extract_streaming.py --text "Order 2 packs of Green Tea at 5.50 each."
    python scripts/extract_streaming.py --text "..." --schema order
    python scripts/extract_streaming.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.extraction.streaming import StreamingExtractor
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


def on_snapshot(snapshot: dict) -> None:
    """Callback for streaming partial results."""
    print(f"  [snapshot] {json.dumps(snapshot, default=str)}")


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
        "--quiet",
        action="store_true",
        help="Suppress streaming snapshots (only show final result).",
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
    logger.info("Using schema: %s (streaming mode)", schema_cls.__name__)

    extractor = StreamingExtractor(
        output_schema=schema_cls,
        model=args.model,
        max_tokens=args.max_tokens,
    )

    callback = None if args.quiet else on_snapshot

    print("\nStreaming partial snapshots:")
    result = extractor.extract_streaming(text, on_snapshot=callback)
    print_extraction_result(result, title=f"{schema_cls.__name__} Extraction (Final)")


if __name__ == "__main__":
    main()

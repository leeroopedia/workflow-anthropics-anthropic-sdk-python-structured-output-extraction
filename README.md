# Structured Output Extraction with Claude

> Extract structured, typed data from natural language using the Anthropic Python SDK's `messages.parse()` and streaming capabilities.

## Overview

### What is this?

This project demonstrates how to get Claude to return structured, validated data instead of free-form text. By defining a Pydantic model that describes the shape of the data you want, the Anthropic SDK automatically constrains Claude's output to match your schema and deserializes the response into a typed Python object.

### Why use this?

When building applications that consume LLM output, you typically need structured data -- not raw text. Without structured output, you'd have to prompt the model to produce JSON, manually parse it, handle malformed responses, and validate the result against your expectations. This workflow eliminates all of that: you define a Pydantic model, call `messages.parse()`, and get back a validated Python object.

### When to use this?

Use this workflow when you need to:

- Extract specific fields from natural language (e.g., order details from customer messages)
- Build data pipelines that consume LLM output as typed inputs
- Classify text with structured labels and confidence scores
- Extract entities (people, organizations, locations) from documents
- Get guaranteed schema compliance from Claude's responses

**Example use cases:**
- Extracting order details (product, price, quantity) from customer messages
- Named entity recognition from news articles or reports
- Sentiment analysis with structured labels and confidence scores
- Parsing resumes, invoices, or receipts into structured records

---

## Quick Start

### Prerequisites

- Python 3.10+
- An Anthropic API key (set as `ANTHROPIC_API_KEY` environment variable)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-anthropics-anthropic-sdk-python-structured-output-extraction.git
cd workflow-anthropics-anthropic-sdk-python-structured-output-extraction
pip install -r requirements.txt
```

### Set your API key

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### Basic Usage

```bash
# Extract order details from text
python scripts/extract.py --text "I'd like to order 2 packs of Green Tea for 5.50 dollars each."

# Extract entities from text
python scripts/extract.py --text "Sarah Chen, CTO of Nexus Technologies in San Francisco, met with Dr. James Wright." --schema entity

# Analyze sentiment
python scripts/extract.py --text "This product exceeded my expectations! Fast shipping and great quality." --schema sentiment

# Stream with partial snapshots
python scripts/extract_streaming.py --text "I'd like to order 2 packs of Green Tea for 5.50 dollars each."
```

---

## Project Structure

```
workflow-anthropics-anthropic-sdk-python-structured-output-extraction/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default extraction settings
├── src/
│   ├── __init__.py
│   ├── schemas/                   # Pydantic output models
│   │   ├── __init__.py
│   │   ├── common.py              # Reusable types (Address, ContactInfo, etc.)
│   │   ├── orders.py              # Order extraction schemas
│   │   ├── entities.py            # Entity extraction schemas
│   │   └── classification.py      # Sentiment/classification schemas
│   ├── extraction/                # Core extraction logic
│   │   ├── __init__.py
│   │   ├── parser.py              # Synchronous extraction via messages.parse()
│   │   └── streaming.py           # Streaming extraction with partial snapshots
│   └── utils/                     # Display and formatting helpers
│       ├── __init__.py
│       └── display.py
├── scripts/                       # CLI entry points
│   ├── extract.py                 # Synchronous extraction script
│   └── extract_streaming.py       # Streaming extraction script
├── examples/                      # Standalone runnable examples
│   ├── basic_order_extraction.py  # Simplest parse() usage
│   ├── streaming_extraction.py    # Streaming with snapshots
│   ├── entity_extraction.py       # Multi-entity extraction
│   └── sentiment_analysis.py      # Text classification
└── tests/
    └── test_schemas.py            # Schema validation tests
```

**Why this structure?** This is a data extraction / inference workflow. Schemas are separated from extraction logic because they evolve independently -- you add new output formats without touching the extraction code. The `scripts/` directory provides CLI entry points, while `examples/` contains minimal standalone demonstrations of each SDK feature.

---

## Configuration

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | Claude model identifier | `claude-sonnet-4-5` |
| `max_tokens` | Maximum response tokens | `1024` |
| `schema` | Output schema to use | `order` |

### Available Schemas

| Schema | Description | Fields |
|--------|-------------|--------|
| `order` | Simple single-item order | `product_name`, `price`, `quantity` |
| `order_detailed` | Multi-item order with metadata | `customer_name`, `items[]`, `shipping_address`, `total_amount` |
| `entity` | Named entity extraction | `people[]`, `organizations[]`, `locations[]`, `dates[]` |
| `sentiment` | Sentiment analysis | `sentiment`, `confidence`, `reasoning` |

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key | Yes |

---

## Detailed Usage

### Step-by-Step Guide

The structured output extraction workflow has four steps:

**1. Define an output schema** as a Pydantic BaseModel:

```python
import pydantic

class Order(pydantic.BaseModel):
    product_name: str
    price: float
    quantity: int
```

**2. Call `messages.parse()`** with your schema as `output_format`:

```python
import anthropic

client = anthropic.Anthropic()
parsed_message = client.messages.parse(
    model="claude-sonnet-4-5",
    messages=[{"role": "user", "content": "Extract: 2 packs of Green Tea at $5.50"}],
    max_tokens=1024,
    output_format=Order,
)
```

**3. Access the parsed output** -- a validated Pydantic model instance:

```python
order = parsed_message.parsed_output
print(order.product_name)  # "Green Tea"
print(order.price)         # 5.5
print(order.quantity)       # 2
```

**4. (Optional) Use streaming** for real-time partial results:

```python
with client.messages.stream(
    model="claude-sonnet-4-5",
    messages=[{"role": "user", "content": "Extract: 2 packs of Green Tea at $5.50"}],
    max_tokens=1024,
    output_format=Order,
) as stream:
    for event in stream:
        if event.type == "text":
            print(event.parsed_snapshot())  # Partial dict as fields fill in

    final = stream.get_final_message()
    print(final.parsed_output)  # Fully validated Order instance
```

### Using the Extractor Classes

For application code, use the provided wrapper classes:

```python
from src.extraction.parser import StructuredExtractor
from src.schemas.orders import Order

extractor = StructuredExtractor(
    output_schema=Order,
    model="claude-sonnet-4-5",
    system_prompt="Extract order details precisely.",
)

result = extractor.extract("I want 3 bags of Coffee at $12 each")
print(result.product_name, result.price, result.quantity)
```

### Defining Custom Schemas

Create any Pydantic BaseModel to define your output structure:

```python
from typing import List, Optional
from pydantic import BaseModel, Field

class InvoiceItem(BaseModel):
    description: str
    amount: float
    tax_rate: Optional[float] = None

class Invoice(BaseModel):
    vendor: str
    items: List[InvoiceItem]
    total: float = Field(description="Total amount including tax")
    due_date: Optional[str] = None
```

Then pass it to the extractor or directly to `messages.parse()`.

---

## Development

### Running Tests

```bash
pytest tests/ -v
```

The test suite validates Pydantic schema definitions independently of the Anthropic API (no API key required).

### Code Style

This project follows standard Python conventions with type hints on all function signatures.

---

## References

- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python) -- Source SDK
- [Anthropic API Documentation](https://docs.anthropic.com) -- Official API docs
- [Pydantic Documentation](https://docs.pydantic.dev) -- Schema validation library

---

## License

MIT

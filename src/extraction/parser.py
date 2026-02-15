"""Synchronous structured output extraction using messages.parse()."""

import logging
from typing import Generic, Optional, Type, TypeVar

import anthropic
from pydantic import BaseModel

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODEL = "claude-sonnet-4-5"
DEFAULT_MAX_TOKENS = 1024


class StructuredExtractor(Generic[T]):
    """Extract structured data from text using Claude's messages.parse() API.

    This class wraps the Anthropic SDK's parse() method to provide a clean
    interface for extracting typed, validated data from natural language text.

    Args:
        output_schema: A Pydantic BaseModel subclass defining the output structure.
        model: The Claude model to use. Defaults to claude-sonnet-4-5.
        max_tokens: Maximum tokens for the response. Defaults to 1024.
        system_prompt: Optional system prompt to guide extraction behavior.

    Example:
        >>> from src.schemas.orders import Order
        >>> extractor = StructuredExtractor(Order)
        >>> result = extractor.extract("I want 3 bags of Coffee at $12 each")
        >>> print(result.product_name, result.price, result.quantity)
        Coffee 12.0 3
    """

    def __init__(
        self,
        output_schema: Type[T],
        model: str = DEFAULT_MODEL,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        system_prompt: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> None:
        self._output_schema = output_schema
        self._model = model
        self._max_tokens = max_tokens
        self._system_prompt = system_prompt
        self._client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()

    def extract(self, text: str) -> T:
        """Extract structured data from the given text.

        Args:
            text: The natural language text to extract data from.

        Returns:
            An instance of the output schema populated with extracted data.

        Raises:
            anthropic.APIError: If the API request fails.
            ValueError: If the response cannot be parsed into the schema.
        """
        logger.info(
            "Extracting %s from text (%d chars)",
            self._output_schema.__name__,
            len(text),
        )

        messages = [{"role": "user", "content": text}]

        kwargs: dict = {
            "model": self._model,
            "messages": messages,
            "max_tokens": self._max_tokens,
            "output_format": self._output_schema,
        }
        if self._system_prompt:
            kwargs["system"] = self._system_prompt

        parsed_message = self._client.messages.parse(**kwargs)

        logger.debug(
            "API response: stop_reason=%s, usage=%s",
            parsed_message.stop_reason,
            parsed_message.usage,
        )

        result = parsed_message.parsed_output
        if result is None:
            raise ValueError(
                f"Failed to parse response into {self._output_schema.__name__}. "
                f"Raw content: {parsed_message.content}"
            )

        logger.info("Successfully extracted %s", self._output_schema.__name__)
        return result

    def extract_with_metadata(self, text: str) -> dict:
        """Extract structured data along with API metadata.

        Args:
            text: The natural language text to extract data from.

        Returns:
            A dictionary containing:
                - parsed_output: The extracted data as a Pydantic model instance.
                - model: The model used for extraction.
                - stop_reason: Why the model stopped generating.
                - usage: Token usage information.
        """
        messages = [{"role": "user", "content": text}]

        kwargs: dict = {
            "model": self._model,
            "messages": messages,
            "max_tokens": self._max_tokens,
            "output_format": self._output_schema,
        }
        if self._system_prompt:
            kwargs["system"] = self._system_prompt

        parsed_message = self._client.messages.parse(**kwargs)

        return {
            "parsed_output": parsed_message.parsed_output,
            "model": parsed_message.model,
            "stop_reason": parsed_message.stop_reason,
            "usage": {
                "input_tokens": parsed_message.usage.input_tokens,
                "output_tokens": parsed_message.usage.output_tokens,
            },
        }

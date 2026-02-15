"""Streaming structured output extraction using messages.stream()."""

import logging
from typing import Callable, Generic, Optional, Type, TypeVar

import anthropic
from pydantic import BaseModel

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODEL = "claude-sonnet-4-5"
DEFAULT_MAX_TOKENS = 1024


class StreamingExtractor(Generic[T]):
    """Extract structured data with real-time streaming updates.

    Uses Claude's streaming API with output_format to provide incremental
    parsed snapshots as data arrives, enabling progressive UI updates.

    Args:
        output_schema: A Pydantic BaseModel subclass defining the output structure.
        model: The Claude model to use. Defaults to claude-sonnet-4-5.
        max_tokens: Maximum tokens for the response. Defaults to 1024.
        system_prompt: Optional system prompt to guide extraction behavior.

    Example:
        >>> from src.schemas.orders import Order
        >>> extractor = StreamingExtractor(Order)
        >>> result = extractor.extract_streaming(
        ...     "I want 3 bags of Coffee at $12 each",
        ...     on_snapshot=lambda snap: print(f"Partial: {snap}"),
        ... )
        >>> print(result.product_name)
        Coffee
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

    def extract_streaming(
        self,
        text: str,
        on_snapshot: Optional[Callable[[dict], None]] = None,
    ) -> T:
        """Extract structured data with streaming partial updates.

        Args:
            text: The natural language text to extract data from.
            on_snapshot: Optional callback invoked with each partial parsed
                snapshot (a dict) as it arrives during streaming.

        Returns:
            The fully parsed and validated output schema instance.

        Raises:
            anthropic.APIError: If the API request fails.
            ValueError: If the final response cannot be parsed into the schema.
        """
        logger.info(
            "Streaming extraction of %s from text (%d chars)",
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

        snapshot_count = 0

        with self._client.messages.stream(**kwargs) as stream:
            for event in stream:
                if event.type == "text" and on_snapshot is not None:
                    snapshot = event.parsed_snapshot()
                    on_snapshot(snapshot)
                    snapshot_count += 1

            final_message = stream.get_final_message()

        logger.debug("Received %d partial snapshots", snapshot_count)

        result = final_message.parsed_output
        if result is None:
            raise ValueError(
                f"Failed to parse streamed response into "
                f"{self._output_schema.__name__}. "
                f"Raw content: {final_message.content}"
            )

        logger.info("Successfully extracted %s via streaming", self._output_schema.__name__)
        return result

"""
Common contract for all chat-format parsers. New formats (Signal, Slack, etc.)
can be added later by subclassing BaseParser and registering with ParserFactory.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class NormalizedMessage:
    sender: str
    text: str
    timestamp: Optional[datetime]
    reply_to_index: Optional[int] = None  # index within this parse batch, if the source exposes it


class ParseError(Exception):
    """Raised when a file cannot be parsed at all (not just a single malformed line)."""


class BaseParser(ABC):
    @abstractmethod
    def parse(self, raw_bytes: bytes) -> List[NormalizedMessage]:
        """Parse raw file bytes into a list of NormalizedMessage, in original order.
        Malformed individual lines/records should be skipped, not fatal."""
        raise NotImplementedError

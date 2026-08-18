"""
Parses JSON chat exports. Accepts either:
- A top-level list of message objects, or
- {"messages": [...]}
Each message object is expected to have flexible keys similar to the CSV parser.
"""
import json
from datetime import datetime
from typing import List, Optional

from app.services.parsing.base_parser import BaseParser, NormalizedMessage, ParseError

SENDER_KEYS = ["sender", "from", "author", "user", "name"]
TEXT_KEYS = ["message", "text", "body", "content"]
TIME_KEYS = ["timestamp", "date", "time", "datetime"]
REPLY_KEYS = ["reply_to", "reply_to_index", "in_reply_to"]


def _first_present(d: dict, keys: List[str]):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return None


def _try_parse_ts(value) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(value)
        except (ValueError, OSError):
            return None
    if isinstance(value, str):
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
    return None


class JsonParser(BaseParser):
    def parse(self, raw_bytes: bytes) -> List[NormalizedMessage]:
        try:
            data = json.loads(raw_bytes.decode("utf-8", errors="replace"))
        except json.JSONDecodeError as exc:
            raise ParseError(f"Invalid JSON file: {exc}") from exc

        if isinstance(data, dict) and "messages" in data:
            records = data["messages"]
        elif isinstance(data, list):
            records = data
        else:
            raise ParseError("JSON must be a list of messages or an object with a 'messages' array.")

        messages: List[NormalizedMessage] = []
        for i, rec in enumerate(records):
            if not isinstance(rec, dict):
                continue  # skip malformed record
            sender = _first_present(rec, SENDER_KEYS)
            body = _first_present(rec, TEXT_KEYS)
            if not sender or not body:
                continue
            ts = _try_parse_ts(_first_present(rec, TIME_KEYS))
            reply_idx = _first_present(rec, REPLY_KEYS)
            try:
                reply_idx = int(reply_idx) if reply_idx is not None else None
            except (TypeError, ValueError):
                reply_idx = None
            messages.append(NormalizedMessage(sender=str(sender).strip(), text=str(body).strip(), timestamp=ts, reply_to_index=reply_idx))

        return messages

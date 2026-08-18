"""
Parses CSV exports. Expected (flexible) columns, case-insensitive:
sender/from/author, message/text/body, timestamp/date/time, reply_to (optional)
"""
import csv
import io
from datetime import datetime
from typing import List, Optional

from app.services.parsing.base_parser import BaseParser, NormalizedMessage, ParseError

SENDER_KEYS = {"sender", "from", "author", "user", "name"}
TEXT_KEYS = {"message", "text", "body", "content"}
TIME_KEYS = {"timestamp", "date", "time", "datetime"}
REPLY_KEYS = {"reply_to", "reply_to_index", "in_reply_to"}


def _match_key(fieldnames, candidates) -> Optional[str]:
    lowered = {f.lower(): f for f in fieldnames}
    for c in candidates:
        if c in lowered:
            return lowered[c]
    return None


def _try_parse_ts(value: str) -> Optional[datetime]:
    if not value:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y %H:%M", "%m/%d/%y %H:%M"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


class CsvParser(BaseParser):
    def parse(self, raw_bytes: bytes) -> List[NormalizedMessage]:
        try:
            text = raw_bytes.decode("utf-8", errors="replace")
            reader = csv.DictReader(io.StringIO(text))
            if not reader.fieldnames:
                raise ParseError("CSV file has no header row.")
        except Exception as exc:
            raise ParseError(f"Could not read CSV file: {exc}") from exc

        sender_col = _match_key(reader.fieldnames, SENDER_KEYS)
        text_col = _match_key(reader.fieldnames, TEXT_KEYS)
        time_col = _match_key(reader.fieldnames, TIME_KEYS)
        reply_col = _match_key(reader.fieldnames, REPLY_KEYS)

        if not sender_col or not text_col:
            raise ParseError(
                "CSV must contain a sender column (sender/from/author) and a "
                "message column (message/text/body)."
            )

        messages: List[NormalizedMessage] = []
        for row in reader:
            sender = (row.get(sender_col) or "").strip()
            body = (row.get(text_col) or "").strip()
            if not sender or not body:
                continue  # skip malformed row, don't fail the whole import
            ts = _try_parse_ts((row.get(time_col) or "").strip()) if time_col else None
            reply_idx = None
            if reply_col and row.get(reply_col):
                try:
                    reply_idx = int(row[reply_col])
                except ValueError:
                    reply_idx = None
            messages.append(NormalizedMessage(sender=sender, text=body, timestamp=ts, reply_to_index=reply_idx))

        return messages

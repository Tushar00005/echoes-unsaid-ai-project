"""
Parses plain-text chat exports, e.g. WhatsApp-style:
"12/03/24, 14:02 - Alice: Are you coming tomorrow?"
Falls back to a generic "Sender: message" pattern if timestamps aren't present.
"""
import re
from datetime import datetime
from typing import List, Optional

from app.services.parsing.base_parser import BaseParser, NormalizedMessage

WHATSAPP_RE = re.compile(
    r"^(?P<date>\d{1,2}/\d{1,2}/\d{2,4}),?\s+(?P<time>\d{1,2}:\d{2}(?:\s?[APap][Mm])?)\s*-\s*"
    r"(?P<sender>[^:]+):\s*(?P<text>.*)$"
)
GENERIC_RE = re.compile(r"^(?P<sender>[^:]{1,60}):\s*(?P<text>.*)$")

DATE_FORMATS = ["%m/%d/%y %H:%M", "%m/%d/%Y %H:%M", "%d/%m/%y %H:%M", "%d/%m/%Y %H:%M"]


def _try_parse_datetime(date_str: str, time_str: str) -> Optional[datetime]:
    time_str = time_str.upper().replace("AM", " AM").replace("PM", " PM").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(f"{date_str} {time_str}", fmt)
        except ValueError:
            continue
    return None


class TxtParser(BaseParser):
    def parse(self, raw_bytes: bytes) -> List[NormalizedMessage]:
        text = raw_bytes.decode("utf-8", errors="replace")
        messages: List[NormalizedMessage] = []
        current: Optional[NormalizedMessage] = None

        for line in text.splitlines():
            line = line.rstrip("\n")
            if not line.strip():
                continue

            m = WHATSAPP_RE.match(line)
            if m:
                ts = _try_parse_datetime(m.group("date"), m.group("time"))
                current = NormalizedMessage(sender=m.group("sender").strip(), text=m.group("text").strip(), timestamp=ts)
                messages.append(current)
                continue

            m = GENERIC_RE.match(line)
            if m and len(m.group("sender").split()) <= 4:
                current = NormalizedMessage(sender=m.group("sender").strip(), text=m.group("text").strip(), timestamp=None)
                messages.append(current)
                continue

            # Continuation of previous message (multi-line message body)
            if current is not None:
                current.text += "\n" + line.strip()
            # else: skip malformed leading line gracefully

        return messages

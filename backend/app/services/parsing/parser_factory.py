"""
Selects the right parser implementation based on file extension / declared source format.
Add new formats here as they're implemented.
"""
from app.services.parsing.base_parser import BaseParser, ParseError
from app.services.parsing.txt_parser import TxtParser
from app.services.parsing.csv_parser import CsvParser
from app.services.parsing.json_parser import JsonParser

_PARSERS = {
    "txt": TxtParser,
    "csv": CsvParser,
    "json": JsonParser,
}


class ParserFactory:
    @staticmethod
    def get_parser(filename: str) -> BaseParser:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        parser_cls = _PARSERS.get(ext)
        if not parser_cls:
            raise ParseError(
                f"Unsupported file format '.{ext}'. Supported formats: {', '.join(_PARSERS)}."
            )
        return parser_cls()

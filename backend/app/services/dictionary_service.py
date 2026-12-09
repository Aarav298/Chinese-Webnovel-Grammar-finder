import re
from pathlib import Path
from app.models.dictionary import DictionaryEntry

def dictionary_entry_parser(line: str) -> DictionaryEntry:
    match = re.fullmatch(
        r"(\S+)\s+(\S+)\s+\[(.*?)\]\s+/(.*)/",
        line
    )

    if not match:
        raise ValueError("Invalid dictionary entry")

    traditional, simplified, pinyin, raw_definitions = match.groups()

    definitions = raw_definitions.split("/")

    if not all(definition.strip() for definition in definitions):
        raise ValueError("Empty definition found")

    return DictionaryEntry(
        traditional=traditional,
        simplified=simplified,
        pinyin=pinyin,
        definitions=definitions
    )

def dictionary_file_reader(path: Path) -> list[DictionaryEntry]:
    entries = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if line.strip().startswith("#"):
                continue

            try:
                entry = dictionary_entry_parser(line.strip())
                entries.append(entry)
            except ValueError as error:
                raise ValueError(f"Invalid entry at line {line_number}: {error}") from error

    return entries
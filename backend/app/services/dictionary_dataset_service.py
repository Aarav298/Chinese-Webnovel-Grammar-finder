from typing import Any
from app.models.dictionary import DictionaryEntry

def dictionary_dataset_builder(entries: list[DictionaryEntry]) -> dict[str, Any]:
    dataset = {
        "metadata": {
            "version": "1.0"
        },
        "simplified_index": {}
    }

    for entry in entries:
        dumped_entry = entry.model_dump()
        dataset["simplified_index"].setdefault(dumped_entry["simplified"], []).append(dumped_entry)

    return dataset
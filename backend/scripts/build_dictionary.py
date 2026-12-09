from pathlib import Path
import json
from app.services.dictionary_service import dictionary_file_reader
from app.services.dictionary_dataset_service import dictionary_dataset_builder

def dictionary_builder():
    file = Path(__file__).resolve().parents[1] / "data" / "dictionary" / "cc_cedict_dictionary_v1.u8"

    dictionary_list = dictionary_file_reader(file)
    dictionary_dataset = dictionary_dataset_builder(dictionary_list)

    output_path = Path(__file__).resolve().parents[1] / "data" / "dictionary" / "dictionary.json"

    with output_path.open("w", encoding="utf-8") as output_file:
        json.dump(dictionary_dataset, output_file, ensure_ascii=False, indent=2)

    index = dictionary_dataset["simplified_index"]

    total_entries = sum(len(entries) for entries in index.values())
    unique_simplified = len(index)

    print(
        f"Exported {total_entries} dictionary entries "
        f"({unique_simplified} unique simplified forms) to {output_path}."
    )

if __name__ == "__main__":
    dictionary_builder()
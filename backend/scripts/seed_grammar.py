import asyncio
import csv
import json
from pathlib import Path
from app.database import create_mongodb_client, get_database_name
from app.models.grammar import GrammarRule

def load_grammar_rules() -> list[GrammarRule]:
    file = Path(__file__).resolve().parent / "data" / "hsk_level_1_grammar.csv"

    rules = []
    seen_ids = set()

    with file.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            rule_id = row["grammar_rule_id"]

            if rule_id in seen_ids:
                raise ValueError(f"Duplicate grammar ID: {rule_id}")
            
            seen_ids.add(rule_id)

            row["examples"] = json.loads(row["examples"])

            rule = GrammarRule.model_validate(row)
            rules.append(rule)

    return rules

async def main():
    rules = load_grammar_rules()
    client = create_mongodb_client()

    try:
        database = client[get_database_name()]
        collection = database["grammar_rules"]

        inserted=0
        updated=0
        unchanged=0

        for rule in rules:
            document = rule.model_dump(by_alias=True)
            document.pop("_id")

            result = await collection.update_one(
                {"_id": rule.grammar_rule_id},
                {"$set": document},
                upsert=True
            )

            if result.upserted_id is not None:
                inserted+=1
            elif result.modified_count==1:
                updated+=1
            else:
                unchanged+=1

        print("Inserted rules: ", inserted)
        print("Updated rules: ", updated)
        print("Unchanged rules: ", unchanged)
    finally:
        await client.close()
        print("MongoDB connection closed")

if __name__== "__main__":
    asyncio.run(main())
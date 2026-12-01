import asyncio
from app.database import create_mongodb_client, get_database_name
from app.models.grammar import GrammarRule

async def main():
    client = create_mongodb_client()

    try:
        database = client[get_database_name()]
        collection = database["grammar_rules"]

        rule = GrammarRule(
            _id="grammar_suiran_danshi",
            pattern="虽然……但是……",
            name="Although... nevertheless...",
            hsk_level=None,
            explanation=(
                "Used to express a contrast between two clauses. "
                "The first clause presents a situation, while the "
                "second introduces a contrasting or unexpected result."
            ),
            usage="虽然 + clause 1，但是 + clause 2",
            examples=[
                {
                    "chinese": "虽然今天很冷，但是我还是出去了。",
                    "translation": (
                        "Although it is cold today, "
                        "I still went out."
                    )
                },
                {
                    "chinese": "虽然他很忙，但是他帮助了我。",
                    "translation": (
                        "Although he is busy, "
                        "he helped me."
                    )
                }
            ]
        )

        document = rule.model_dump(by_alias=True)

        result = await collection.update_one(
            {"_id": rule.grammar_rule_id},
            {"$setOnInsert": document},
            upsert=True
        )

        if result.upserted_id is not None:
            print("Grammar rule inserted successfully!")
        else:
            print("Grammar rule already exists. No changes made.")

        stored_document = await collection.find_one(
            {"_id": rule.grammar_rule_id}
        )

        if stored_document is None:
            raise RuntimeError("Grammar rule was not found after insertion")

        retrieved_rule = GrammarRule.model_validate(stored_document)

        print("\nRetrieved grammar rule:")
        print("ID:", retrieved_rule.grammar_rule_id)
        print("Pattern:", retrieved_rule.pattern)
        print("Explanation:", retrieved_rule.explanation)
        print("Examples:", retrieved_rule.examples)

        print("\nGrammar catalogue test PASSED!")

    finally:
        await client.close()
        print("MongoDB connection closed")

if __name__== "__main__":
    asyncio.run(main())
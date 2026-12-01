import asyncio
from app.services.grammar_service import get_by_id
from app.database import create_mongodb_client, get_database_name
from app.models.grammar import GrammarRule

async def main():
    client = create_mongodb_client()
    database = client[get_database_name()]
    collection = database["grammar_rules"]

    try:
        existing_rule = await get_by_id(collection, "grammar_suiran_danshi")

        assert existing_rule is not None
        assert isinstance(existing_rule, GrammarRule)

        print("Existing rule lookup PASSED:", existing_rule.pattern)

        nonexisting_rule = await get_by_id(collection, "grammar_doesnt_exist")

        assert nonexisting_rule is None

        print("Nonexistent rule lookup PASSED")

        print("\nGrammar service tests PASSED!")

    finally:
        await client.close()
        print("MongoDB client closed")

if __name__ == "__main__":
    asyncio.run(main())
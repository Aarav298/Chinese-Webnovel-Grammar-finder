from pymongo.asynchronous.collection import AsyncCollection
from app.models.grammar import GrammarRule

async def get_by_id(collection: AsyncCollection, grammar_rule_id: str) -> GrammarRule | None:
    document = await collection.find_one(
        {"_id": grammar_rule_id}
    )

    if document is None:
        return None
    
    return GrammarRule.model_validate(document)

async def get_all_rules(collection: AsyncCollection)-> list[GrammarRule]:
    documents = await collection.find({}).to_list(length=None)

    return [
        GrammarRule.model_validate(document)
        for document in documents
    ]
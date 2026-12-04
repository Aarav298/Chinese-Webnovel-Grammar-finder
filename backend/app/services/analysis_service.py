from app.services.grammar_service import get_all_rules
from app.services.gemini_service import generate_analysis
from app.models.analysis import AnalyzeResponse, SentenceAnalysis
from pymongo.asynchronous.collection import AsyncCollection

async def analyze_text(collection: AsyncCollection, text: str) -> AnalyzeResponse:
    grammar_rules = await get_all_rules(collection)

    response = await generate_analysis(text, grammar_rules)

    rules = []

    rules_by_id = {
        rule.grammar_rule_id: rule
        for rule in grammar_rules
    }

    for rule in response.analyses:
        single = None

        if rule.grammar_rule_id is not None:
            single = rules_by_id.get(rule.grammar_rule_id)

        converted = {
            "grammar_rule_id": single.grammar_rule_id if single else None,
            "sentence": rule.sentence,
            "pattern": single.pattern if single else None,
            "name": single.name if single else None,
            "hsk_level": single.hsk_level if single else None,
            "explanation": single.explanation if single else None,
            "usage": single.usage if single else None,
            "examples": single.examples if single else []
        }
        rules.append(SentenceAnalysis.model_validate(converted))

    return AnalyzeResponse.model_validate({"analyses": rules})
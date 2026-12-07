from app.services.grammar_service import get_all_rules
from app.services.gemini_service import generate_analysis
from app.services.chapter_split_service import convert_text_to_indexed_sentences
from app.services.sentence_segmentation_service import segment_text
from app.models.analysis import AnalyzeResponse, SentenceAnalysis, SentenceAnalysisResponse
from pymongo.asynchronous.collection import AsyncCollection

async def analyze_text(collection: AsyncCollection, text: str) -> list[SentenceAnalysis]:
    grammar_rules = await get_all_rules(collection)

    indexed_sentences = convert_text_to_indexed_sentences(text)

    response = await generate_analysis(indexed_sentences, grammar_rules)

    rules = []

    rules_by_id = {
        rule.grammar_rule_id: rule
        for rule in grammar_rules
    }

    sentences_by_index = {}
    for paragraph in indexed_sentences:
        for sentence in paragraph:
            sentences_by_index[sentence["index"]] = sentence["text"]

    for rule in response.analyses:
        single = None

        if rule.grammar_rule_id is not None:
            single = rules_by_id.get(rule.grammar_rule_id)

        converted = {
            "grammar_rule_id": single.grammar_rule_id if single else None,
            "index": rule.index,
            "sentence": sentences_by_index[rule.index],
            "pattern": single.pattern if single else None,
            "name": single.name if single else None,
            "hsk_level": single.hsk_level if single else None,
            "explanation": single.explanation if single else None,
            "usage": single.usage if single else None,
            "examples": single.examples if single else []
        }
        rules.append(SentenceAnalysis.model_validate(converted))

    return rules

async def analyze_text_response(collection: AsyncCollection, text: str) -> AnalyzeResponse:
    analyses = await analyze_text(collection, text)

    response = []
    
    for analysis in analyses:
        analysis = analysis.model_dump()
        tokens = segment_text(analysis["sentence"])
        analysis["tokens"] = tokens

        analysis = SentenceAnalysisResponse.model_validate(analysis)
        response.append(analysis)

    return AnalyzeResponse.model_validate({"analyses": response})
from pymongo.asynchronous.collection import AsyncCollection
from app.models.analysis import AnalyzeResponse, SentenceAnalysis
from app.services.cache_service import upsert_extraction, get_extraction, upsert_analysis, get_analysis
from app.services.extraction_service import extract_chapter_text
from app.services.analysis_service import analyze_text, build_analysis_response
from app.cache_versions import CATALOGUE_VERSION, PROMPT_VERSION

async def analyze_chapter(grammar_collection: AsyncCollection, chapters_collection: AsyncCollection, analyses_collection: AsyncCollection, url: str) -> AnalyzeResponse:
    extraction = await get_extraction(chapters_collection, url)

    if extraction is not None:
        text = extraction.content
    else:
        text = await extract_chapter_text(url)
        await upsert_extraction(chapters_collection, url, text)

    analysis = await get_analysis(analyses_collection, url)

    if analysis is not None and analysis.prompt_version == PROMPT_VERSION and analysis.catalogue_version == CATALOGUE_VERSION:
        analyses = []
        for each in analysis.analyses:
            analyses.append(SentenceAnalysis.model_validate(each))
    else:
        analyses = await analyze_text(grammar_collection, text)
        await upsert_analysis(analyses_collection, url, analyses)

    return build_analysis_response(analyses)
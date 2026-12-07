"""This module provides service to analyze a chapter given a url."""

from pymongo.asynchronous.collection import AsyncCollection
from app.models.analysis import SentenceAnalysis
from app.models.chapter import Sentence, Paragraph, Chapter
from app.services.cache_service import upsert_extraction, get_extraction, upsert_analysis, get_analysis
from app.services.extraction_service import extract_chapter_text
from app.services.analysis_service import analyze_text
from app.services.sentence_segmentation_service import segment_text
from app.services.chapter_split_service import convert_text_to_indexed_sentences
from app.cache_versions import CATALOGUE_VERSION, PROMPT_VERSION

async def analyze_chapter(grammar_collection: AsyncCollection, chapters_collection: AsyncCollection, analyses_collection: AsyncCollection, url: str) -> Chapter:
    extraction = await get_extraction(chapters_collection, url)

    if extraction is not None:
        text = extraction.content
    else:
        text = await extract_chapter_text(url)
        await upsert_extraction(chapters_collection, url, text)

    indexed_sentences = convert_text_to_indexed_sentences(text)

    analysis = await get_analysis(analyses_collection, url)

    if analysis is not None and analysis.prompt_version == PROMPT_VERSION and analysis.catalogue_version == CATALOGUE_VERSION:
        analyses = []
        for each in analysis.analyses:
            analyses.append(SentenceAnalysis.model_validate(each))
    else:
        analyses = await analyze_text(grammar_collection, text)
        await upsert_analysis(analyses_collection, url, analyses)

    return build_chapter(indexed_sentences, analyses)

def build_chapter(indexed_sentences: list[list[dict[str, int | str]]], analyses: list[SentenceAnalysis]) -> Chapter:

    analyses_by_index = {
        analysis.index: analysis
        for analysis in analyses
    }

    paragraphs = []

    for paragraph in indexed_sentences:
        sentences = []
        for sentence in paragraph:
            sentence["tokens"] = segment_text(sentence["text"])
            sentence["analysis"] = analyses_by_index.get(sentence["index"])
            validated_sentence = Sentence.model_validate(sentence)
            sentences.append(validated_sentence)

        validated_paragraph = Paragraph.model_validate({"sentences": sentences})
        paragraphs.append(validated_paragraph)

    return Chapter.model_validate({"paragraphs": paragraphs})
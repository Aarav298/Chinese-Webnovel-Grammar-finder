import hashlib
from pymongo.asynchronous.collection import AsyncCollection
from app.models.cache import AnalysisCache, ExtractionCache
from app.models.analysis import SentenceAnalysis
from app.cache_versions import PROMPT_VERSION, CATALOGUE_VERSION

def get_chapter_id(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()

async def upsert_extraction(collection: AsyncCollection, url: str, text: str):
    chapter_id = get_chapter_id(url)

    extraction = ExtractionCache.model_validate({
        "chapter_id": chapter_id,
        "url": url,
        "content": text
    })

    document = extraction.model_dump(mode="json", by_alias=True)
    document.pop("_id")

    await collection.update_one(
        {"_id": extraction.chapter_id},
        {"$set": document},
        upsert=True
    )

async def get_extraction(collection: AsyncCollection, url: str) -> ExtractionCache | None:
    chapter_id = get_chapter_id(url)

    document = await collection.find_one(
        {"_id": chapter_id}
    )

    if document is None:
        return None

    return ExtractionCache.model_validate(document)

async def upsert_analysis(collection: AsyncCollection, url: str, analyses: list[SentenceAnalysis]):
    chapter_id = get_chapter_id(url)

    analysis = AnalysisCache.model_validate({
        "chapter_id": chapter_id,
        "prompt_version": PROMPT_VERSION,
        "catalogue_version": CATALOGUE_VERSION,
        "analyses": analyses
    })

    document = analysis.model_dump(mode="json", by_alias=True)
    document.pop("_id")

    await collection.update_one(
        {"_id": chapter_id},
        {"$set": document},
        upsert=True
    )

async def get_analysis(collection: AsyncCollection, url: str) -> AnalysisCache | None:
    chapter_id = get_chapter_id(url)

    document = await collection.find_one(
        {"_id": chapter_id}
    )

    if document is None:
        return None

    return AnalysisCache.model_validate(document)
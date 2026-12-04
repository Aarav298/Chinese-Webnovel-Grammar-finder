from pydantic import BaseModel, Field, AnyHttpUrl, ConfigDict
from app.models.analysis import SentenceAnalysis

class ExtractionCache(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    chapter_id : str = Field(alias="_id", min_length=1)
    url: AnyHttpUrl
    content: str = Field(min_length=1)

class AnalysisCache(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    chapter_id: str = Field(alias="_id", min_length=1)
    prompt_version: int = Field(ge=1)
    catalogue_version: int = Field(ge=1)
    analyses: list[SentenceAnalysis]
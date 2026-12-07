from pydantic import BaseModel, Field
from app.models.analysis import SentenceAnalysis

class Sentence(BaseModel):
    index: int = Field(ge=0, description="Index of the sentence in the chapter")
    text: str = Field(min_length=1)
    tokens: list[str] = Field(default_factory=list)
    analysis: SentenceAnalysis | None = Field(default=None)

class Paragraph(BaseModel):
    sentences: list[Sentence] = Field(default_factory=list)

class Chapter(BaseModel):
    paragraphs: list[Paragraph] = Field(default_factory=list)
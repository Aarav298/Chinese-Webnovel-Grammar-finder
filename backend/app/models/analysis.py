from pydantic import BaseModel, Field, StringConstraints, AnyHttpUrl
from typing import Annotated

class AnalyzeRequest(BaseModel):
    text: Annotated[str, StringConstraints(pattern=r".*\S.*")]

class AnalyzeUrlRequest(BaseModel):
    url: AnyHttpUrl

class SentenceAnalysis(BaseModel):
    sentence: str = Field(description="The original sentence")
    pattern: str | None = Field(default=None, description="The grammatical pattern in the sentence")
    hsk_level: int | None = Field(default=None, ge=1, le=6, description="Approximate hsk level of the grammar point")
    explanation: str | None = Field(default=None, description="A concise explanation in english of the grammar pattern")

class AnalyzeResponse(BaseModel):
    analyses: list[SentenceAnalysis] = Field(description="A list of all the sentences and the grammar points in them")

class GrammarSelection(BaseModel):
    sentence: str = Field(description="The original sentence", min_length=1)
    grammar_rule_id: str | None = Field(description="Matching grammar rule ID, or null if no candidate matches", min_length=1)

class GrammarSelectionResponse(BaseModel):
    analyses: list[GrammarSelection]
from pydantic import BaseModel, Field, StringConstraints, AnyHttpUrl
from typing import Annotated
from app.models.grammar import GrammarExample

class AnalyzeRequest(BaseModel):
    text: Annotated[str, StringConstraints(pattern=r".*\S.*")]

class AnalyzeUrlRequest(BaseModel):
    url: AnyHttpUrl

class SentenceAnalysis(BaseModel):
    grammar_rule_id: str | None = Field(default=None, description="Unique id of the corresponding grammar rule")
    index: int = Field(ge=0, description="Position of the sentence in the chapter")
    sentence: str = Field(description="The original sentence")
    pattern: str | None = Field(default=None, description="The grammatical pattern in the sentence")
    name: str | None = Field(default=None, description="English name of the grammar rule")
    hsk_level: str | None = Field(default=None, description="Approximate hsk level of the grammar point")
    explanation: str | None = Field(default=None, description="A concise explanation in english of the grammar pattern")
    usage: str | None = Field(default=None, description="How the rule is used")
    examples: list[GrammarExample] = Field(default_factory=list)

class SentenceAnalysisResponse(SentenceAnalysis):
    tokens: list[str] = Field(default_factory=list)

class AnalyzeResponse(BaseModel):
    analyses: list[SentenceAnalysisResponse] = Field(description="A list of all the sentences and the grammar points in them")

class GrammarSelection(BaseModel):
    index: int = Field(ge=0, description="The position of the sentence in the chapter")
    grammar_rule_id: str | None = Field(description="Matching grammar rule ID, or null if no candidate matches", min_length=1)

class GrammarSelectionResponse(BaseModel):
    analyses: list[GrammarSelection]
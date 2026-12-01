from pydantic import BaseModel, ConfigDict, Field

class GrammarExample(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chinese: str = Field(min_length=1)
    translation: str = Field(min_length=1)

class GrammarRule(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        extra="forbid"
    )

    grammar_rule_id: str = Field(
        alias="_id",
        min_length=1,
        description="Stable unique identifier for this grammar rule"
    )

    pattern: str = Field(min_length=1)
    name: str = Field(min_length=1)
    hsk_level: int | None = Field(default=None, ge=1, le=6)
    explanation: str = Field(min_length=1)
    usage: str = Field(min_length=1)
    examples: list[GrammarExample] = Field(min_length=1)
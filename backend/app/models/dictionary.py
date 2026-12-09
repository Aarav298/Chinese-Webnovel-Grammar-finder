from pydantic import BaseModel, Field

class DictionaryEntry(BaseModel):
    traditional: str = Field(min_length=1)
    simplified: str = Field(min_length=1)
    pinyin: str = Field(min_length=1)
    definitions: list[str] = Field(min_length=1)
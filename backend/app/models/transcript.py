from pydantic import BaseModel, Field

class TranscriptCue(BaseModel):
    text: str = Field(min_length=1)
    start: float = Field(ge=0)
    duration: float = Field(gt=0)

class Transcript(BaseModel):
    video_id: str = Field(min_length=11, max_length=11)
    language: str = Field(min_length=1)
    language_code: str = Field(min_length=1)
    is_generated: bool
    cues: list[TranscriptCue] = Field(min_length=1)

class TranscriptTrack(BaseModel):
    language: str = Field(min_length=1)
    language_code: str = Field(min_length=1)
    is_generated: bool
    is_translatable: bool

class TranscriptTrackResponse(BaseModel):
    video_id: str = Field(min_length=11, max_length=11)
    tracks: list[TranscriptTrack]

class TranscriptTrackRequest(BaseModel):
    url: str = Field(min_length=1)

class TranscriptSelectionRequest(BaseModel):
    video_id: str = Field(min_length=11, max_length=11)
    language_code: str = Field(min_length=1)
    is_generated: bool
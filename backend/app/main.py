from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.middleware.gzip import GZipMiddleware

from pathlib import Path

from app.models.analysis import AnalyzeRequest, AnalyzeResponse, AnalyzeUrlRequest
from app.models.chapter import Chapter
from app.models.transcript import TranscriptTrackResponse, Transcript, TranscriptTrackRequest, TranscriptSelectionRequest

from app.services.analysis_service import analyze_text_response
from app.services.gemini_service import AnalysisUnavailableError
from app.services.extraction_service import ChapterExtractionError, UnsupportedChapterUrlError
from app.services.chapter_service import analyze_chapter
from app.services.video.youtube_transcript_service import get_video_subtitles, get_youtube_transcript, InvalidYouTubeUrlError, TranscriptUnavailableError, TranscriptExtractionError, TranscriptLanguageNotFoundError

from contextlib import asynccontextmanager
from app.database import create_mongodb_client, get_database_name

@asynccontextmanager
async def lifespan(app: FastAPI):
    client = create_mongodb_client()

    try:
        await client.admin.command("ping")
        app.state.mongodb_client = client
        app.state.mongodb = client[get_database_name()]
        print("Connected to MongoDB Atlas")

        yield

    finally:
        await client.close()
        print("MongoDB connection closed")

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

@app.get('/health')
def health():
    return {'status':'OK'}

@app.get('/dictionary')
async def get_dictionary():
    dictionary_path = Path(__file__).resolve().parents[1] / "data" / "dictionary" / "dictionary.json"
    return FileResponse(dictionary_path, media_type="application/json")

@app.post("/analyze", response_model= AnalyzeResponse)
async def analyze(body: AnalyzeRequest, http_request: Request):
    collection = http_request.app.state.mongodb["grammar_rules"]
    try:
        return await analyze_text_response(collection, body.text)
    except AnalysisUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="Analysis service is temporarily unavailable"
        )

@app.post("/analyze-url", response_model=Chapter)
async def analyze_url(body: AnalyzeUrlRequest, http_request: Request):
    grammar_collection = http_request.app.state.mongodb["grammar_rules"]
    chapters_collection = http_request.app.state.mongodb["chapters"]
    analyses_collection = http_request.app.state.mongodb["chapter_analyses"]

    try:
        return await analyze_chapter(grammar_collection, chapters_collection, analyses_collection, str(body.url))
    
    except UnsupportedChapterUrlError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except ChapterExtractionError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )

    except AnalysisUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="Analysis service is temporarily unavailable"
        )

@app.post("/video/subtitles", response_model=TranscriptTrackResponse)
async def get_subtitle_tracks(request: TranscriptTrackRequest):
    try:
        return get_video_subtitles(request.url)
    
    except InvalidYouTubeUrlError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except TranscriptUnavailableError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except TranscriptExtractionError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        )

@app.post("/video/subtitles/select", response_model=Transcript)
async def get_transcript(request: TranscriptSelectionRequest):
    try:
        return get_youtube_transcript(request.video_id, request.language_code, request.is_generated)

    except TranscriptLanguageNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except TranscriptExtractionError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        )
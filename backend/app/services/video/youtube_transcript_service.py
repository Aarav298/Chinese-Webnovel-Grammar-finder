from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import parse_qs, urlparse
from app.models.transcript import Transcript, TranscriptCue, TranscriptTrack, TranscriptTrackResponse

class InvalidYouTubeUrlError(Exception):
    pass

class TranscriptUnavailableError(Exception):
    pass

class TranscriptLanguageNotFoundError(Exception):
    pass

class TranscriptExtractionError(Exception):
    pass

def get_youtube_id(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        raise InvalidYouTubeUrlError("A valid YouTube URL is required.")

    url = url.strip()

    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)

    allowed_domains = {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "youtu.be",
        "www.youtu.be"
    }

    if parsed.scheme not in ("http", "https"):
        raise InvalidYouTubeUrlError("Unsupported URL scheme.")

    if parsed.hostname not in allowed_domains:
        raise InvalidYouTubeUrlError("Invalid YouTube domain.")

    path_parts = [part for part in parsed.path.split("/") if part]

    video_id = None

    if parsed.hostname in ("youtu.be", "www.youtu.be"):
        if path_parts:
            video_id = path_parts[0]

    elif parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [None])[0]

    elif len(path_parts) == 2 and path_parts[0] in (
        "embed",
        "shorts",
        "v"
    ):
        video_id = path_parts[1]

    if not video_id or len(video_id) != 11:
        raise InvalidYouTubeUrlError("Could not extract a valid video ID.")

    return video_id

def get_available_transcripts(video_id: str) -> list[TranscriptTrack]:
    try:
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)

        tracks = [
            TranscriptTrack(
                language=transcript.language,
                language_code=transcript.language_code,
                is_generated=transcript.is_generated,
                is_translatable=transcript.is_translatable
            )
            for transcript in transcript_list
        ]

        if not tracks:
            raise TranscriptUnavailableError("No subtitles are available for this video.")

        return tracks

    except TranscriptUnavailableError:
        raise

    except Exception as exc:
        raise TranscriptExtractionError(
            "Could not retrieve available extraction tracks."
        ) from exc

def get_youtube_transcript(video_id: str, language_code: str, is_generated: bool) -> Transcript:
    try:
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)

        selected_transcript = None

        for transcript in transcript_list:
            if (
                transcript.language_code == language_code
                and transcript.is_generated == is_generated
            ):
                selected_transcript = transcript
                break

        if selected_transcript is None:
            raise TranscriptLanguageNotFoundError(
                f"No matching transcript found for language: {language_code}"
            )

        fetched_transcript = selected_transcript.fetch()

        cues = [
            TranscriptCue(
                text=snippet.text,
                start=snippet.start,
                duration=snippet.duration
            )
            for snippet in fetched_transcript
        ]

        return Transcript(
            video_id=fetched_transcript.video_id,
            language=fetched_transcript.language,
            language_code=fetched_transcript.language_code,
            is_generated=fetched_transcript.is_generated,
            cues=cues
        )

    except TranscriptLanguageNotFoundError:
        raise

    except Exception as exc:
        raise TranscriptExtractionError(
            "Could not retrieve the requested transcript."
        ) from exc

def get_video_subtitles(url: str) -> TranscriptTrackResponse:
    video_id = get_youtube_id(url)
    tracks = get_available_transcripts(video_id)
    return TranscriptTrackResponse(
        video_id=video_id,
        tracks=tracks
    )
import pytest
from types import SimpleNamespace
from unittest.mock import MagicMock

from app.services.video import youtube_transcript_service as service

from app.services.video.youtube_transcript_service import (
    get_youtube_id,
    get_available_transcripts,
    get_youtube_transcript,
    InvalidYouTubeUrlError,
    TranscriptUnavailableError,
    TranscriptLanguageNotFoundError,
    TranscriptExtractionError
)

def test_get_youtube_id():
    url = "https://www.youtube.com/watch?v=HHegIH4YqUI"
    assert get_youtube_id(url) == "HHegIH4YqUI"

    invalid_url = "https://www.youtube.com/watch?v=HHegIH4YqU"
    with pytest.raises(
        InvalidYouTubeUrlError,
        match="Could not extract a valid video ID."
    ):
        get_youtube_id(invalid_url)


@pytest.mark.parametrize("url", [
    "https://www.youtube.com/watch?v=HHegIH4YqUI",
    "https://youtube.com/watch?v=HHegIH4YqUI",
    "https://youtu.be/HHegIH4YqUI",
    "https://www.youtu.be/HHegIH4YqUI",
    "https://youtube.com/shorts/HHegIH4YqUI",
    "https://youtube.com/embed/HHegIH4YqUI",
    "https://youtube.com/v/HHegIH4YqUI",
    "https://m.youtube.com/watch?v=HHegIH4YqUI"
])
def test_supported_youtube_urls(url):
    assert get_youtube_id(url) == "HHegIH4YqUI"


@pytest.mark.parametrize("url", [
    "",
    "not a url",
    "https://notyoutube.com/watch?v=HHegIH4YqUI",
    "https://youtube.com/playlist?list=HHegIH4YqUI",
    "https://youtube.com/watch",
    "https://youtube.com/shorts/invalid",
    "ftp://youtube.com/watch?v=HHegIH4YqUI"
])
def test_invalid_youtube_urls(url):
    with pytest.raises(InvalidYouTubeUrlError):
        get_youtube_id(url)

def test_get_available_transcripts(monkeypatch):

    fake_transcripts = [
        SimpleNamespace(
            language="Chinese (Simplified)",
            language_code="zh-Hans",
            is_generated=True,
            is_translatable=True
        ),
        SimpleNamespace(
            language="Chinese (Traditional)",
            language_code="zh-Hant",
            is_generated=False,
            is_translatable=True
        )
    ]

    mock_api = MagicMock()
    mock_api.list.return_value = fake_transcripts

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    result = get_available_transcripts("HHegIH4YqUI")

    assert len(result) == 2

    assert result[0].language == "Chinese (Simplified)"
    assert result[0].language_code == "zh-Hans"
    assert result[0].is_generated is True
    assert result[0].is_translatable is True

    assert result[1].language == "Chinese (Traditional)"
    assert result[1].language_code == "zh-Hant"
    assert result[1].is_generated is False


def test_no_transcripts_available(monkeypatch):

    mock_api = MagicMock()
    mock_api.list.return_value = []

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    with pytest.raises(TranscriptUnavailableError):
        get_available_transcripts("HHegIH4YqUI")


def test_transcript_discovery_failure(monkeypatch):

    mock_api = MagicMock()
    mock_api.list.side_effect = Exception("Network failure")

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    with pytest.raises(TranscriptExtractionError):
        get_available_transcripts("HHegIH4YqUI")

class FakeFetchedTranscript:
    def __init__(self, video_id, language, language_code, is_generated, snippets):
        self.video_id = video_id
        self.language = language
        self.language_code = language_code
        self.is_generated = is_generated
        self.snippets = snippets

    def __iter__(self):
        return iter(self.snippets)

def test_get_youtube_transcript(monkeypatch):

    fake_snippets = [
        SimpleNamespace(
            text="你好",
            start=1.2,
            duration=0.8
        ),
        SimpleNamespace(
            text="你今天怎么样？",
            start=2.0,
            duration=1.5
        )
    ]

    fake_fetched_transcript = FakeFetchedTranscript(
        video_id="HHegIH4YqUI",
        language="Chinese (Simplified)",
        language_code="zh-Hans",
        is_generated=True,
        snippets=fake_snippets,
    )

    fake_transcript = SimpleNamespace(
        language="Chinese (Simplified)",
        language_code="zh-Hans",
        is_generated=True,
        is_translatable=True,
        fetch=MagicMock(return_value=fake_fetched_transcript),
    )

    fake_fetched_transcript.__iter__ = lambda self: iter(self.snippets)

    fake_transcript.fetch = MagicMock(
        return_value=fake_fetched_transcript
    )

    mock_transcript_list = MagicMock()
    mock_transcript_list.__iter__.return_value = iter([fake_transcript])

    mock_api = MagicMock()
    mock_api.list.return_value = mock_transcript_list

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    result = get_youtube_transcript(
        video_id="HHegIH4YqUI",
        language_code="zh-Hans",
        is_generated=True
    )

    assert result.video_id == "HHegIH4YqUI"
    assert result.language_code == "zh-Hans"
    assert result.is_generated is True

    assert len(result.cues) == 2

    assert result.cues[0].text == "你好"
    assert result.cues[0].start == 1.2
    assert result.cues[0].duration == 0.8

    assert result.cues[1].text == "你今天怎么样？"
    assert result.cues[1].start == 2.0
    assert result.cues[1].duration == 1.5

    fake_transcript.fetch.assert_called_once()


def test_requested_language_not_found(monkeypatch):

    fake_transcript = SimpleNamespace(
        language="English",
        language_code="en",
        is_generated=False
    )

    mock_api = MagicMock()
    mock_api.list.return_value = [fake_transcript]

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    with pytest.raises(TranscriptLanguageNotFoundError):
        get_youtube_transcript(
            video_id="HHegIH4YqUI",
            language_code="zh-Hans",
            is_generated=True
        )


def test_requested_track_type_not_found(monkeypatch):

    fake_transcript = SimpleNamespace(
        language="Chinese (Simplified)",
        language_code="zh-Hans",
        is_generated=False
    )

    mock_api = MagicMock()
    mock_api.list.return_value = [fake_transcript]

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    with pytest.raises(TranscriptLanguageNotFoundError):
        get_youtube_transcript(
            video_id="HHegIH4YqUI",
            language_code="zh-Hans",
            is_generated=True
        )


def test_transcript_fetch_failure(monkeypatch):

    fake_transcript = MagicMock()
    fake_transcript.language_code = "zh-Hans"
    fake_transcript.is_generated = True
    fake_transcript.fetch.side_effect = Exception("Network failure")

    mock_api = MagicMock()
    mock_api.list.return_value = [fake_transcript]

    monkeypatch.setattr(
        service,
        "YouTubeTranscriptApi",
        lambda: mock_api
    )

    with pytest.raises(TranscriptExtractionError):
        get_youtube_transcript(
            video_id="HHegIH4YqUI",
            language_code="zh-Hans",
            is_generated=True
        )
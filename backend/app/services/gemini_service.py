import os
from google import genai
from google.genai import types
from google.genai import errors
from ..models.analysis import GrammarSelectionResponse
from app.models.grammar import GrammarRule
from dotenv import load_dotenv
from pathlib import Path

class AnalysisUnavailableError(Exception):
    """Raised when the analysis service is temporarily unavailable."""
    pass

load_dotenv(Path(__file__).resolve().parents[2]/".env")

client = genai.Client(
    api_key = os.environ["GEMINI_API_KEY"]
)

async def generate_analysis(text: str, grammar_candidates: list[GrammarRule]) -> GrammarSelectionResponse:
    grammar_candidates_text = "\n".join(
        f"""
        ID: {candidate.grammar_rule_id}
        Pattern: {candidate.pattern}
        Name: {candidate.name}
        Explanation: {candidate.explanation}
        Usage: {candidate.usage}
        """
        for candidate in grammar_candidates
    )

    if not grammar_candidates_text:
        grammar_candidates_text = "No grammar candidates available."

    prompt = f"""
You are a Chinese language tutor. Analyze the following Chinese passage sentence by sentence.
Only analyze the exact sentences that are in the passage.

Follow these instructions:
- Analyze the passage sentence by sentence.
- Select the single most educationally useful grammar pattern in that sentence.
- Prefer meaningful grammatical constructions over trivial observations.
- Preserve each original Chinese sentence.
- Choose the most suitable grammar point from the available list of grammar candidates.
- Return the original sentence exactly as it appears in the passage.
- Return the matching grammar_rule_id, or null if no candidate matches.
- Do this for each sentence in the passage.
- You MUST select an ID exactly as provided in the grammar candidates.
- Never invent, modify, or guess a grammar rule ID.
- If none of the candidates appropriately describes the grammar in a sentence, return null for grammar_rule_id.
- Return exactly one analysis per sentence, including sentences for which no candidate matches.

Chinese passage:
{text}

Grammar candidates:
{grammar_candidates_text}
"""
    try:
        response = await client.aio.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GrammarSelectionResponse,
            ),
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return GrammarSelectionResponse.model_validate_json(response.text)
    except errors.ServerError as e:
        if e.code == 503:
            raise AnalysisUnavailableError() from e
        raise
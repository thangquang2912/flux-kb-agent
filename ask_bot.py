"""CLI sanity-check helper querying the Gemini File Search Store as OptiBot."""

from __future__ import annotations

import sys
from pathlib import Path

from google import genai
from google.genai import types

from src.config import load_config
from src.uploader import get_or_create_store

DEFAULT_QUESTION = "How do I add a YouTube video?"
SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "system.txt"


def load_system_prompt(path: Path = SYSTEM_PROMPT_PATH) -> str:
    """Load the verbatim OptiBot system instruction from disk."""
    if not path.exists():
        raise FileNotFoundError(f"System prompt file not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def _extract_grounding_sources(response: types.GenerateContentResponse) -> list[str]:
    """Collect unique retrieved document titles from Gemini grounding metadata."""
    candidates = getattr(response, "candidates", None) or []
    if not candidates:
        return []
    grounding = getattr(candidates[0], "grounding_metadata", None)
    chunks = getattr(grounding, "grounding_chunks", None) or []
    sources: list[str] = []
    for chunk in chunks:
        retrieved = getattr(chunk, "retrieved_context", None)
        title = getattr(retrieved, "title", None)
        if title and title not in sources:
            sources.append(str(title))
    return sources


def ask_question(question: str = DEFAULT_QUESTION) -> tuple[str, list[str], str, str]:
    """Query the configured Gemini File Search Store with OptiBot's system prompt."""
    config = load_config()
    api_key = config.require_api_key()
    system_prompt = load_system_prompt()

    client = genai.Client(api_key=api_key)
    store_name = get_or_create_store(client, config.gemini_store_name)

    response = client.models.generate_content(
        model=config.gemini_model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[
                types.Tool(
                    file_search=types.FileSearch(
                        file_search_store_names=[store_name],
                    )
                )
            ],
        ),
    )

    answer_text = (response.text or "").strip()
    sources = _extract_grounding_sources(response)
    return answer_text, sources, store_name, config.gemini_model


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    question = " ".join(args).strip() or DEFAULT_QUESTION

    answer_text, sources, store_name, model_name = ask_question(question)
    print(f"Model: {model_name}")
    print(f"Store: {store_name}")
    print(f"Question: {question}")
    print("-" * 60)
    print(answer_text)
    if sources:
        print("-" * 60)
        print("Grounding sources:", ", ".join(sources))
    return 0


if __name__ == "__main__":
    sys.exit(main())

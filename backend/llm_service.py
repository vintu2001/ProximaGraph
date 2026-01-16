import google.generativeai as genai

from config import settings


def _configure() -> None:
    genai.configure(api_key=settings.GEMINI_API_KEY)


def get_embedding(text: str) -> list:
    _configure()
    result = genai.embed_content(
        model=settings.GEMINI_EMBEDDING_MODEL,
        content=text,
        task_type="retrieval_document",
    )
    return result["embedding"]


def rewrite_query(query: str) -> str:
    _configure()
    model = genai.GenerativeModel(settings.GEMINI_TEXT_MODEL)
    prompt = (
        "Rewrite the following user search query to improve recall for a social graph search. "
        "Return only the rewritten query, no explanation.\n\n"
        f"Query: {query}"
    )
    response = model.generate_content(prompt)
    return response.text.strip()


def enrich_bio(bio: str) -> str:
    _configure()
    model = genai.GenerativeModel(settings.GEMINI_TEXT_MODEL)
    prompt = (
        "Expand the following user bio with additional relevant keywords for better search indexing. "
        "Keep the result under 200 words. Return only the enriched bio.\n\n"
        f"Bio: {bio}"
    )
    response = model.generate_content(prompt)
    return response.text.strip()

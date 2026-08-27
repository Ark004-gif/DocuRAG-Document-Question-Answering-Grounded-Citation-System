import time
import re
from typing import List, Optional, Callable
import chromadb.utils.embedding_functions as ef
from google import genai
from app.config import settings

_local_ef = None


def get_local_embedding_function():
    """Initializes and caches the local ONNX embedding model (all-MiniLM-L6-v2)."""
    global _local_ef
    if _local_ef is None:
        _local_ef = ef.DefaultEmbeddingFunction()
    return _local_ef


def get_genai_client() -> genai.Client:
    """Initializes and returns the Google GenAI client using configured API key."""
    if not settings.is_api_key_valid():
        raise ValueError("API key is missing or unconfigured. Please set GOOGLE_API_KEY or GEMINI_API_KEY.")
    return genai.Client(api_key=settings.get_effective_api_key())


def embed_texts(
    texts: List[str],
    model: Optional[str] = None,
    progress_callback: Optional[Callable[[int, int], None]] = None
) -> List[List[float]]:
    """
    Generate embeddings for a list of text strings using the configured embedding model
    (Local ONNX all-MiniLM-L6-v2 or Gemini API embedding).

    Args:
        texts: List of text strings to embed
        model: Embedding model name (defaults to settings.embedding_model)
        progress_callback: Optional callback(current_count, total_count)

    Returns:
        List of float vectors corresponding to each input text.
    """
    if not texts:
        return []

    target_model = model or settings.embedding_model

    # Use high-performance local ONNX model if specified or by default
    if not target_model or any(k in target_model.lower() for k in ["all-minilm", "local", "default", "onnx"]):
        local_ef = get_local_embedding_function()
        raw_embeddings = local_ef(texts)
        result = [[float(v) for v in vec] for vec in raw_embeddings]
        if progress_callback:
            progress_callback(len(result), len(texts))
        return result


    # Otherwise use Google Gemini API embedding with graceful fallback to local ONNX if quota is exceeded
    client = get_genai_client()
    all_embeddings: List[List[float]] = []
    total_texts = len(texts)

    for idx, text in enumerate(texts):
        max_retries = 3
        base_delay = 5.0

        for attempt in range(max_retries):
            try:
                res = client.models.embed_content(
                    model=target_model,
                    contents=text,
                )

                if hasattr(res, "embedding") and res.embedding:
                    vec = res.embedding.values
                elif hasattr(res, "embeddings") and res.embeddings:
                    vec = res.embeddings[0].values
                else:
                    raise RuntimeError("No embedding values returned from API.")

                all_embeddings.append(vec)
                break
            except Exception as e:
                err_str = str(e)
                if ("429" in err_str or "RESOURCE_EXHAUSTED" in err_str) and attempt == max_retries - 1:
                    print(f"\n[API Quota Exhausted] Switching remaining {total_texts - idx} chunks to local ONNX embedding model...")
                    local_ef = get_local_embedding_function()
                    remaining_texts = texts[idx:]
                    raw_rem = local_ef(remaining_texts)
                    all_embeddings.extend([list(vec) for vec in raw_rem])
                    if progress_callback:
                        progress_callback(len(all_embeddings), total_texts)
                    return all_embeddings
                elif ("429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "503" in err_str or "500" in err_str) and attempt < max_retries - 1:
                    match = re.search(r"retry in (\d+(?:\.\d+)?)s", err_str, re.IGNORECASE)
                    wait_time = float(match.group(1)) + 1.0 if match else base_delay
                    time.sleep(wait_time)
                else:
                    raise e

        if progress_callback:
            progress_callback(len(all_embeddings), total_texts)

        if idx < total_texts - 1:
            time.sleep(0.65)

    return all_embeddings


def embed_query(query: str, model: Optional[str] = None) -> List[float]:
    """
    Generate an embedding vector for a single search query.

    Args:
        query: User question/query string
        model: Embedding model name (defaults to settings.embedding_model)

    Returns:
        Vector embedding as a list of floats.
    """
    if not query or not query.strip():
        raise ValueError("Query text cannot be empty.")

    embeddings = embed_texts([query.strip()], model=model)
    return embeddings[0]

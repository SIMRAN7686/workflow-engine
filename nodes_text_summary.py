from typing import Optional, Dict, Any, List

State = Dict[str, Any]


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.split())


def split_text(state: State) -> Optional[str]:
    """
    Split the original text into roughly equal-sized chunks.
    Stores:
      - state["chunks"]: List[str]
    """
    text = state.get("text", "")
    text = _normalize_whitespace(text)

    if not text:
        state["chunks"] = []
        return None

    max_chunk_words = state.get("max_chunk_words", 60)

    words = text.split()
    chunks: List[str] = []
    current: List[str] = []

    for word in words:
        current.append(word)
        if len(current) >= max_chunk_words:
            chunks.append(" ".join(current))
            current = []

    if current:
        chunks.append(" ".join(current))

    state["chunks"] = chunks
    return "summarize_chunks"  # jump directly to next logical node


def summarize_chunks(state: State) -> Optional[str]:
    """
    Create a very cheap 'summary' for each chunk.
    For now we just take the first N words of each chunk.
    Stores:
      - state["chunk_summaries"]: List[str]
    """
    chunks: List[str] = state.get("chunks", [])
    summary_word_limit = state.get("chunk_summary_words", 20)

    summaries: List[str] = []
    for chunk in chunks:
        words = chunk.split()
        if len(words) <= summary_word_limit:
            summaries.append(chunk)
        else:
            short = " ".join(words[:summary_word_limit]) + "..."
            summaries.append(short)

    state["chunk_summaries"] = summaries
    return "merge_summaries"


def merge_summaries(state: State) -> Optional[str]:
    """
    Merge individual chunk summaries into a single intermediate summary.
    Stores:
      - state["summary"]: str
    """
    summaries: List[str] = state.get("chunk_summaries", [])
    if not summaries:
        state["summary"] = ""
        return None

    merged = " ".join(summaries)
    state["summary"] = _normalize_whitespace(merged)
    return "refine_summary"


def refine_summary(state: State) -> Optional[str]:
    """
    Iteratively trim the summary until it fits within the target length.
    """
    target_length = state.get("target_length", 200)
    summary = state.get("summary", "")

    summary = _normalize_whitespace(summary)

    if len(summary) <= target_length:
        state["summary"] = summary
        return None

    trimmed = summary[:target_length]

    last_space = trimmed.rfind(" ")
    if last_space > 0:
        trimmed = trimmed[:last_space]

    if not trimmed.endswith("."):
        trimmed = trimmed.rstrip() + "."

    state["summary"] = trimmed
    return "refine_summary"

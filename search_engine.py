import json
import os
import re
import unicodedata
from Levenshtein import distance

# ---------------------------------------------------------------------------
# Index loading
# ---------------------------------------------------------------------------

DOCUMENT_FOLDER = "documents"

with open("index.json", "r") as fh:
    content_index: dict = json.load(fh)

INDEX_WORDS: list[str] = list(content_index.keys())

with open("filename_index.json", "r") as fh:
    filename_index: dict = json.load(fh)

# ---------------------------------------------------------------------------
# In-memory cache
# ---------------------------------------------------------------------------

SEARCH_CACHE: dict = {}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Highlighting — 3-tier priority system
# ---------------------------------------------------------------------------
#
# Tier 1 (gold   #FFD700) — exact full-phrase match  ("machine learning")
# Tier 2 (orange #FF9800) — individual query word matched exactly
# Tier 3 (yellow #FFD54F) — fuzzy / stem match (Levenshtein ≤ 1 per 4 chars)
#
# Algorithm:
#   1. Collect all match spans with their tier from the *plain* text.
#   2. Resolve overlaps: higher-priority (lower tier number) wins; within the
#      same tier, the longer span wins; ties broken by earlier start position.
#   3. Reassemble the string, injecting <span> tags only around winning spans.
#      This avoids the classic bug of running regex substitutions sequentially
#      on text that already contains HTML (tags get double-highlighted).
# ---------------------------------------------------------------------------

_TIER_STYLES: dict[int, str] = {
    1: "background:#FFD700;color:black;font-weight:bold;",   # gold   – full phrase
    2: "background:#FF9800;color:black;font-weight:bold;",   # orange – exact word
    3: "background:#FFD54F;color:black;font-weight:bold;",   # yellow – fuzzy
}


def _normalize(text: str) -> str:
    """Lowercase + strip accents for accent-insensitive matching."""
    return unicodedata.normalize("NFD", text.lower()).encode("ascii", "ignore").decode()


def _collect_spans(
    text: str,
    query: str,
    words: list[str],
) -> list[tuple[int, int, int]]:
    """
    Return a list of (start, end, tier) tuples for all matches found in *text*.
    Operates on the raw text (no HTML) so positions are always valid.
    """
    spans: list[tuple[int, int, int]] = []
    norm_text = _normalize(text)

    # Tier 1: exact phrase (only meaningful for multi-word queries).
    if len(words) > 1:
        phrase = _normalize(query)
        for m in re.finditer(re.escape(phrase), norm_text):
            spans.append((m.start(), m.end(), 1))

    # Tier 2: each individual word, exact.
    for word in words:
        pattern = re.compile(r"\b" + re.escape(_normalize(word)) + r"\b")
        for m in pattern.finditer(norm_text):
            spans.append((m.start(), m.end(), 2))

    # Tier 3: fuzzy — scan every whitespace-delimited token in the text and
    # accept tokens whose normalised edit distance to any query word is within
    # the per-word threshold (1 edit per 4 chars, minimum 1).
    for m in re.finditer(r"\b\w+\b", norm_text):
        token = m.group()
        for word in words:
            norm_word = _normalize(word)
            threshold = max(1, len(norm_word) // 4)
            if distance(token, norm_word) <= threshold:
                spans.append((m.start(), m.end(), 3))
                break  # One query word is enough to claim this token.

    return spans


def _resolve_overlaps(
    spans: list[tuple[int, int, int]],
) -> list[tuple[int, int, int]]:
    """
    Given a list of (start, end, tier) spans, return a non-overlapping subset.
    Precedence: lower tier > longer span > earlier start.
    """
    # Sort: tier asc (best first), then length desc, then start asc.
    sorted_spans = sorted(spans, key=lambda s: (s[2], -(s[1] - s[0]), s[0]))

    accepted: list[tuple[int, int, int]] = []
    covered: list[tuple[int, int]] = []  # Intervals already claimed.

    for start, end, tier in sorted_spans:
        # Check for overlap with any already-accepted span.
        if any(start < c_end and end > c_start for c_start, c_end in covered):
            continue
        accepted.append((start, end, tier))
        covered.append((start, end))

    # Return in document order for easy reassembly.
    return sorted(accepted, key=lambda s: s[0])


def highlight_terms(text: str, words: list[str], query: str = "") -> str:
    """
    Highlight *words* (and optionally the full *query* phrase) in *text* using
    a 3-tier colour priority scheme.  Safe against double-highlighting because
    substitutions are applied to the original plain text, never to HTML.
    """
    if not words or not text:
        return text

    query = query or " ".join(words)
    raw_spans = _collect_spans(text, query, words)
    if not raw_spans:
        return text

    winning = _resolve_overlaps(raw_spans)

    # Reassemble: copy plain-text segments, wrap matched segments in spans.
    parts: list[str] = []
    cursor = 0
    for start, end, tier in winning:
        if cursor < start:
            parts.append(text[cursor:start])
        style = _TIER_STYLES[tier]
        parts.append(f"<span style='{style}'>{text[start:end]}</span>")
        cursor = end
    parts.append(text[cursor:])

    return "".join(parts)


def get_line_snippet(
    filepath: str,
    query_words: list[str],
    before: int = 1,
    after: int = 1,
) -> str | None:
    """Return a few lines of context around the first matching line in a text file."""
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            lines = fh.readlines()
    except (FileNotFoundError, UnicodeDecodeError, PermissionError):
        return None

    normalized = [w.lower() for w in query_words]
    for idx, line in enumerate(lines):
        if any(w in line.lower() for w in normalized):
            start = max(0, idx - before)
            end = min(len(lines), idx + after + 1)
            return "\n".join(lines[i].rstrip("\n") for i in range(start, end))

    return None


def get_preview_snippet(preview: str, words: list[str], radius: int = 80) -> str:
    """Extract a short snippet from stored preview text centred on the first match."""
    if not preview:
        return ""

    preview_lower = preview.lower()
    for word in words:
        idx = preview_lower.find(word.lower())
        if idx != -1:
            start = max(0, idx - radius)
            end = min(len(preview), idx + len(word) + radius)
            prefix = "..." if start > 0 else ""
            suffix = "..." if end < len(preview) else ""
            return f"{prefix}{preview[start:end].strip()}{suffix}"

    # No match found – return a safe truncation of the full preview.
    if len(preview) <= 200:
        return preview
    return f"{preview[:200].rstrip()}..."


def _build_search_results(
    results: dict,
    words: list[str],
    corrected_words: list[str] | None = None,
) -> list[dict]:
    """Build result dicts with snippet extraction and keyword highlighting."""
    highlight_words = corrected_words or words
    highlight_query = " ".join(highlight_words)
    search_results = []

    for doc in list(results.values())[:30]:
        ext = os.path.splitext(doc["path"])[1].lower()

        if ext in {".txt", ".md"}:
            snippet = get_line_snippet(doc["path"], highlight_words)
        else:
            snippet = get_preview_snippet(doc.get("preview", ""), highlight_words)

        if not snippet:
            snippet = doc.get("preview", "")

        search_results.append(
            {
                "file": doc["file"],
                "path": doc["path"],
                "snippet": highlight_terms(snippet, highlight_words, query=highlight_query),
            }
        )

    return search_results


# ---------------------------------------------------------------------------
# Spell correction
# ---------------------------------------------------------------------------

# Pre-sort index words by length so we can skip clearly bad candidates early.
_SORTED_INDEX_WORDS: list[str] = sorted(INDEX_WORDS, key=len)


def _correct_word(search_word: str) -> str:
    """Return the closest indexed word, or the original if no good match exists."""
    threshold = max(3, len(search_word) // 2)
    best_match = search_word
    min_dist = float("inf")

    for indexed_word in _SORTED_INDEX_WORDS[:10_000]:
        # Skip words whose length difference alone exceeds the threshold – the
        # Levenshtein distance can never be less than |len_a - len_b|.
        if abs(len(indexed_word) - len(search_word)) >= min_dist:
            continue
        dist = distance(search_word, indexed_word)
        if dist < min_dist:
            min_dist = dist
            best_match = indexed_word
            if min_dist == 0:
                break  # Exact match – no need to keep searching.

    return best_match if min_dist <= threshold else search_word


# ---------------------------------------------------------------------------
# Core search functions
# ---------------------------------------------------------------------------

def _intersect_index(index: dict, words: list[str]) -> dict | None:
    """Return the intersection of document sets for every word in *words*."""
    results: dict | None = None
    for word in words:
        if word not in index:
            return {}  # Any missing word makes the intersection empty.
        docs = {doc["path"]: doc for doc in index[word]}
        results = docs if results is None else {p: results[p] for p in results if p in docs}
    return results or {}


def search_content(query: str) -> dict:
    cache_key = f"content:{query.lower().strip()}"
    if cache_key in SEARCH_CACHE:
        return SEARCH_CACHE[cache_key]

    query = query.lower().strip()
    words = query.split()

    # --- Normal (exact) search ---
    results = _intersect_index(content_index, words)
    if results:
        result = {
            "query": query,
            "corrected_query": None,
            "results": _build_search_results(results, words),
        }
        SEARCH_CACHE[cache_key] = result
        return result

    # --- Spell-corrected search (skip for long queries – too costly) ---
    if len(words) > 3:
        result = {"query": query, "corrected_query": None, "results": []}
        SEARCH_CACHE[cache_key] = result
        return result

    corrected_words = [_correct_word(w) for w in words]
    corrected_query = " ".join(corrected_words)

    results = _intersect_index(content_index, corrected_words)
    search_results = (
        _build_search_results(results, words, corrected_words=corrected_words)
        if results
        else []
    )

    result = {
        "query": query,
        "corrected_query": corrected_query if corrected_query != query else None,
        "results": search_results,
    }
    SEARCH_CACHE[cache_key] = result
    return result


def search_files(query: str) -> list[dict]:
    words = query.lower().split()
    results: set | None = None

    for word in words:
        if word not in filename_index:
            return []  # Intersection is empty.
        docs = {(doc["file"], doc["path"]) for doc in filename_index[word]}
        results = docs if results is None else results & docs

    if not results:
        return []

    return [{"file": file, "path": path, "snippet": ""} for file, path in results]


def search(query: str, mode: str = "all") -> dict:
    cache_key = f"{mode}:{query.lower()}"
    if cache_key in SEARCH_CACHE:
        return SEARCH_CACHE[cache_key]

    if mode == "files":
        result = {"query": query, "corrected_query": None, "results": search_files(query)}
        SEARCH_CACHE[cache_key] = result
        return result

    if mode == "content":
        result = search_content(query)
        SEARCH_CACHE[cache_key] = result
        return result

    # --- "all" mode: merge file-name and content results ---
    file_results = search_files(query)
    content_data = search_content(query)

    file_paths = {f["path"] for f in file_results}

    # Deduplicate content results against file results, then merge.
    # File results come first (exact filename matches rank higher).
    seen_paths: set[str] = set()
    merged: list[dict] = []

    for item in file_results:
        if item["path"] not in seen_paths:
            seen_paths.add(item["path"])
            merged.append(item)

    for item in content_data["results"]:
        if item["path"] not in seen_paths:
            seen_paths.add(item["path"])
            merged.append(item)

    # Separate content results that weren't already covered by file results.
    unique_content = [r for r in content_data["results"] if r["path"] not in file_paths]

    result = {
        "query": query,
        "corrected_query": content_data.get("corrected_query"),
        "filename_results": file_results[:20],
        "content_results": unique_content[:20],
        "results": merged[:40],
    }
    SEARCH_CACHE[cache_key] = result
    return result
import hashlib
import re
import unicodedata

from x_finance_agent.collector.types import CollectedPost

CASHTAG_RE = re.compile(r"\$([A-Z][A-Z0-9]{0,4})\b")
HASHTAG_RE = re.compile(r"#([A-Za-z][A-Za-z0-9_]*)")


def normalize_post(post: CollectedPost) -> dict[str, object]:
    normalized_text = " ".join(unicodedata.normalize("NFKC", post.content_text).split())
    tickers_hint = sorted(set(CASHTAG_RE.findall(normalized_text)))
    hashtags = sorted(set(HASHTAG_RE.findall(normalized_text)))
    dedupe_key = hashlib.sha256(normalized_text.lower().encode("utf-8")).hexdigest()
    return {
        "post_id": post.post_id,
        "normalized_text": normalized_text,
        "language": "en",
        "tickers_hint": tickers_hint,
        "hashtags": hashtags,
        "dedupe_key": dedupe_key,
    }


from collections import defaultdict

from slugify import slugify

from x_finance_agent.extraction.schemas import ExtractedEvent


def cluster_key_for_event(event: ExtractedEvent) -> str:
    ticker_part = "-".join(sorted(event.tickers)) or "none"
    topic_part = slugify(event.event_title, separator="-")
    return f"{event.event_type}:{ticker_part}:{topic_part}"


def merge_events_by_cluster(events: list[ExtractedEvent]) -> dict[str, list[ExtractedEvent]]:
    grouped: dict[str, list[ExtractedEvent]] = defaultdict(list)
    for event in events:
        grouped[cluster_key_for_event(event)].append(event)
    return dict(grouped)


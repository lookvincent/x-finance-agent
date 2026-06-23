from x_finance_agent.aggregation.service import cluster_key_for_event, merge_events_by_cluster
from x_finance_agent.extraction.schemas import ExtractedEvent


def test_merge_events_by_cluster_groups_same_theme_and_tickers() -> None:
    events = [
        ExtractedEvent(
            event_title="Fed cut odds rise",
            event_type="macro",
            tickers=["QQQ"],
            stance="bullish",
            thesis="Cuts support growth",
            logic_chain=["inflation cools"],
            confidence=0.8,
        ),
        ExtractedEvent(
            event_title="Fed cut odds rise",
            event_type="macro",
            tickers=["QQQ"],
            stance="bullish",
            thesis="Lower yields help QQQ",
            logic_chain=["rates lower"],
            confidence=0.74,
        ),
    ]

    groups = merge_events_by_cluster(events)

    assert len(groups) == 1
    first_key = cluster_key_for_event(events[0])
    assert len(groups[first_key]) == 2


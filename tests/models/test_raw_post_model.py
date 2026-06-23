import pytest
from sqlalchemy.exc import IntegrityError

from x_finance_agent.models.raw_post import RawPost


@pytest.mark.asyncio
async def test_raw_posts_are_unique_by_platform_and_post_id(db_session) -> None:
    db_session.add(
        RawPost(
            platform="x",
            source_tab="following",
            post_id="19001",
            author_handle="macro_view",
            author_name="Macro View",
            content_text="Fed cut odds are rising",
            posted_at=None,
            captured_at=None,
            metrics_json={"like_count": 10},
            urls_json=[],
            media_json=[],
            snapshot_status="complete",
        )
    )
    db_session.add(
        RawPost(
            platform="x",
            source_tab="following",
            post_id="19001",
            author_handle="macro_view",
            author_name="Macro View",
            content_text="Fed cut odds are rising",
            posted_at=None,
            captured_at=None,
            metrics_json={"like_count": 10},
            urls_json=[],
            media_json=[],
            snapshot_status="complete",
        )
    )

    with pytest.raises(IntegrityError):
        await db_session.commit()


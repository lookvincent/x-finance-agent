from alembic import op
import sqlalchemy as sa

revision = "20260623_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "raw_posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("platform", sa.String(length=20), nullable=False),
        sa.Column("source_tab", sa.String(length=30), nullable=False),
        sa.Column("post_id", sa.String(length=40), nullable=False),
        sa.Column("author_handle", sa.String(length=100), nullable=False),
        sa.Column("author_name", sa.String(length=200), nullable=False),
        sa.Column("content_text", sa.Text(), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True)),
        sa.Column("captured_at", sa.DateTime(timezone=True)),
        sa.Column("metrics_json", sa.JSON(), nullable=False),
        sa.Column("urls_json", sa.JSON(), nullable=False),
        sa.Column("media_json", sa.JSON(), nullable=False),
        sa.Column("snapshot_status", sa.String(length=30), nullable=False),
        sa.UniqueConstraint("platform", "post_id", name="uq_raw_posts_platform_post_id"),
    )
    op.create_table(
        "normalized_posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("raw_post_id", sa.Integer(), sa.ForeignKey("raw_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("normalized_text", sa.Text(), nullable=False),
        sa.Column("language", sa.String(length=10), nullable=False),
        sa.Column("tickers_hint", sa.JSON(), nullable=False),
        sa.Column("hashtags", sa.JSON(), nullable=False),
        sa.Column("dedupe_key", sa.String(length=64), nullable=False),
        sa.UniqueConstraint("dedupe_key", name="uq_normalized_posts_dedupe_key"),
    )
    op.create_table(
        "raw_comments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("post_id", sa.Integer(), sa.ForeignKey("raw_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("comment_id", sa.String(length=40), nullable=False),
        sa.Column("author_handle", sa.String(length=100), nullable=False),
        sa.Column("content_text", sa.Text(), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True)),
        sa.Column("metrics_json", sa.JSON(), nullable=False),
        sa.UniqueConstraint("post_id", "comment_id", name="uq_raw_comments_post_id_comment_id"),
    )
    op.create_table(
        "filter_results",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("normalized_post_id", sa.Integer(), sa.ForeignKey("normalized_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("is_finance", sa.Boolean(), nullable=False),
        sa.Column("finance_score", sa.Integer(), nullable=False),
        sa.Column("signal_score", sa.Integer(), nullable=False),
        sa.Column("noise_score", sa.Integer(), nullable=False),
        sa.Column("tickers_json", sa.JSON(), nullable=False),
        sa.Column("reason_tags", sa.JSON(), nullable=False),
        sa.Column("model_version", sa.String(length=50), nullable=False),
        sa.UniqueConstraint("normalized_post_id", name="uq_filter_results_normalized_post_id"),
    )


def downgrade() -> None:
    op.drop_table("filter_results")
    op.drop_table("raw_comments")
    op.drop_table("normalized_posts")
    op.drop_table("raw_posts")

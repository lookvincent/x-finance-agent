from datetime import date

from apscheduler.schedulers.asyncio import AsyncIOScheduler


def register_jobs(scheduler: AsyncIOScheduler, daily_pipeline, validation_pipeline) -> None:  # noqa: ANN001
    async def run_daily() -> None:
        await daily_pipeline.run(report_date=date.today())

    async def run_weekly_validation() -> None:
        await validation_pipeline.run()

    scheduler.add_job(run_daily, trigger="cron", hour=8, minute=0)
    scheduler.add_job(run_weekly_validation, trigger="cron", day_of_week="sun", hour=9, minute=0)

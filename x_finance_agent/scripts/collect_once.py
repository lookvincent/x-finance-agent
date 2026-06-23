import asyncio

from x_finance_agent.runtime import run_collect_once_from_env


async def main() -> None:
    report_path = await run_collect_once_from_env()
    print(report_path)


if __name__ == "__main__":
    asyncio.run(main())


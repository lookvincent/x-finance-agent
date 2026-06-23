import asyncio

from x_finance_agent.runtime import run_cdp_smoke_test_from_env


async def main() -> None:
    result = await run_cdp_smoke_test_from_env()
    print(f"endpoint={result.endpoint}")
    print(f"page_count={result.page_count}")
    print(f"has_x_page={result.has_x_page}")
    for url in result.x_page_urls:
        print(url)


if __name__ == "__main__":
    asyncio.run(main())

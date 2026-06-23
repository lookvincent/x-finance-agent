from typing import Any

from openai import AsyncOpenAI
from pydantic import BaseModel


class JSONLLMClient:
    def __init__(self, api_key: str, model: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def complete_json(self, prompt: str, schema: type[BaseModel]) -> Any:
        response = await self._client.responses.parse(
            model=self._model,
            input=prompt,
            text_format=schema,
        )
        return response.output_parsed


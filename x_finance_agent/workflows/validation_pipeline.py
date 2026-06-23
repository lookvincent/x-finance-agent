class ValidationPipeline:
    def __init__(self, validation_service) -> None:  # noqa: ANN001
        self._validation_service = validation_service

    async def run(self) -> list[dict[str, str]]:
        return await self._validation_service.run_pending_validations()


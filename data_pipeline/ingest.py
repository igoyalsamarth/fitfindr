class IngestData:

    async def ingest(self, data: str) -> None:
        try:
            print(data)
        except Exception as e:
            print(e)
            return None

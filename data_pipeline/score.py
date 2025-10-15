class ScoreData:

    async def score(self, data: str) -> str:
        try:
            print(data)
            return data
        except Exception as e:
            print(e)
            return ""

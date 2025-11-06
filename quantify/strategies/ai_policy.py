import pandas as pd

from ..models.llm_provider import LLMProvider


class AIPolicy:
    def __init__(self, provider: LLMProvider):
        self.provider = provider

    def __call__(self, df: pd.DataFrame, i: int) -> int:
        if i < 20:
            return 0
        row = df.loc[i]
        snippet = df.iloc[max(0, i - 20): i][["close", "ma5", "ma20", "rsi14"]].tail(5)
        prompt = (
            "You are a trading assistant. Given recent features, output one of: buy, hold, sell.\n"
            f"Latest close={row['close']:.2f}, ma5={row['ma5']:.2f}, ma20={row['ma20']:.2f}, rsi14={row['rsi14']:.2f}.\n"
            f"Recent tail rows: {snippet.to_dict(orient='records')}\n"
            "Respond with a single word: buy, hold, or sell."
        )
        return self.provider.generate_signal(prompt)


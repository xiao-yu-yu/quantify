from typing import Optional

from .qwen_adapter import QwenClient


class LLMProvider:
    def __init__(self, provider: str, model: str, temperature: float = 0.0):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self._client: Optional[QwenClient] = None
        if provider == "qwen":
            self._client = QwenClient(model=model, temperature=temperature)

    def generate_signal(self, text: str) -> int:
        if self.provider == "mock":
            return 0
        if self.provider == "qwen" and self._client is not None:
            resp = self._client.complete(text)
            return _parse_signal(resp)
        # extend for openai if needed
        return 0


def _parse_signal(text: str) -> int:
    lowered = text.strip().lower()
    if "buy" in lowered or "long" in lowered:
        return 1
    if "sell" in lowered or "flat" in lowered or "short" in lowered:
        return -1 if "short" in lowered else 0
    try:
        val = int(lowered)
        return max(-1, min(1, val))
    except Exception:
        return 0


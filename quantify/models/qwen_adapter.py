import os
from typing import Optional


class QwenClient:
    def __init__(self, model: str, temperature: float = 0.0):
        self.model = model
        self.temperature = temperature
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        # lazy import: only if available
        try:
            from dashscope import Generation  # type: ignore

            self._sdk: Optional[object] = Generation
        except Exception:
            self._sdk = None

    def complete(self, prompt: str) -> str:
        if not self.api_key or not self._sdk:
            return "hold"
        os.environ.setdefault("DASHSCOPE_API_KEY", self.api_key)
        # minimal text completion
        try:
            result = self._sdk.call(
                model=self.model,
                prompt=prompt,
                temperature=self.temperature,
            )
            output = getattr(result, "output_text", None)
            if isinstance(output, str):
                return output
            return str(result)
        except Exception:
            return "hold"


"""The LLM behind the research agent, over the OpenAI-compatible chat API that Gnani's Evon
and Google's Gemini both offer. Goes away when the agent moves to LangChain (see llm.py)."""

import logging
import time

import httpx

logger = logging.getLogger("research")

# A 429 is retried after 2, 4 and 8 s, except when a daily quota is used up: waiting
# seconds won't help then, so it fails and the scheduler retries the episode later.
RETRY_DELAYS_S = (2, 4, 8)


class LlmClient:
    def __init__(
        self, url: str, headers: dict, model: str, reasoning_effort: str, cap_output: bool
    ) -> None:
        self._url = url
        self._headers = {"User-Agent": "podcast-agent/0.1", **headers}
        self._model = model
        self._reasoning_effort = reasoning_effort
        # False when the model's thinking counts against max_tokens and can't be turned
        # off: a cap would cut the answer short.
        self._cap_output = cap_output

    def chat(self, payload: dict, timeout: float) -> dict:
        """The first choice of a chat completion: its message and finish_reason."""
        body = {"model": self._model, "reasoning_effort": self._reasoning_effort, **payload}
        if not self._cap_output:
            body.pop("max_tokens", None)
        for delay in (*RETRY_DELAYS_S, None):
            response = httpx.post(self._url, headers=self._headers, json=body, timeout=timeout)
            if response.status_code != 429 or delay is None or "quota" in response.text.lower():
                break
            logger.info("LLM 429 (%s), retrying in %d s", response.text[:200], delay)
            time.sleep(delay)
        response.raise_for_status()
        return response.json()["choices"][0]


def evon(api_key: str) -> LlmClient:
    """Gnani's Evon. Reasoning off: with it on, Evon spent all its tokens thinking and
    wrote nothing. Its daily token quota is 100,000."""
    return LlmClient(
        "https://api.vachana.ai/v1/chat/completions",
        # Gnani's Cloudflare rejects some default client user agents (hence User-Agent above)
        {"X-API-Key-ID": api_key},
        "evon-v3.5",
        reasoning_effort="none",
        cap_output=True,
    )


def gemini(api_key: str, model: str) -> LlmClient:
    """Google's Gemini. Thinking can't be turned off on Gemini 3 and later, so it runs at
    the lowest level, without an output cap."""
    return LlmClient(
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        {"Authorization": f"Bearer {api_key}"},
        model,
        reasoning_effort="minimal",
        cap_output=False,
    )

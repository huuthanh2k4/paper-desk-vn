from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Optional


def _clean(value: Optional[str]) -> str:
    return (value or "").strip()


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    base_url: str
    api_key: str
    model: str
    timeout_seconds: int = 60

    @classmethod
    def from_env(cls) -> "LLMConfig":
        base_url = _clean(os.environ.get("PAPER_DESK_LLM_BASE_URL")).rstrip("/")
        return cls(
            provider=_clean(os.environ.get("PAPER_DESK_LLM_PROVIDER")) or "openai-compatible",
            base_url=base_url,
            api_key=_clean(os.environ.get("PAPER_DESK_LLM_API_KEY")),
            model=_clean(os.environ.get("PAPER_DESK_LLM_MODEL")),
            timeout_seconds=int(_clean(os.environ.get("PAPER_DESK_LLM_TIMEOUT")) or "60"),
        )

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.api_key and self.model)

    def public_status(self) -> dict[str, Any]:
        # Never expose secrets.
        return {
            "provider": self.provider,
            "base_url": self.base_url or None,
            "model": self.model or None,
            "configured": self.configured,
            "api_key_set": bool(self.api_key),
            "timeout_seconds": self.timeout_seconds,
        }

    def chat_completions_url(self) -> str:
        base = self.base_url.rstrip("/")
        if base.endswith("/v1"):
            return f"{base}/chat/completions"
        return f"{base}/v1/chat/completions"


class LLMNotConfiguredError(RuntimeError):
    pass


class LLMRequestError(RuntimeError):
    pass


def _extract_text(payload: dict[str, Any]) -> str:
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0] or {}
        message = first.get("message") or {}
        content = message.get("content")
        if isinstance(content, str):
            return content.strip()
        # Some providers return list content parts.
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
            if parts:
                return "\n".join(parts).strip()
        text = first.get("text")
        if isinstance(text, str):
            return text.strip()
    # Fallbacks for non-standard responses.
    for key in ("output_text", "text", "message"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    raise LLMRequestError("Phản hồi LLM không đúng định dạng chat completions.")


def chat(
    message: str,
    *,
    system: Optional[str] = None,
    config: Optional[LLMConfig] = None,
) -> dict[str, Any]:
    cfg = config or LLMConfig.from_env()
    if not cfg.configured:
        missing = []
        if not cfg.base_url:
            missing.append("PAPER_DESK_LLM_BASE_URL")
        if not cfg.api_key:
            missing.append("PAPER_DESK_LLM_API_KEY")
        if not cfg.model:
            missing.append("PAPER_DESK_LLM_MODEL")
        raise LLMNotConfiguredError(
            "Chưa cấu hình LLM API. Thiếu: " + ", ".join(missing)
        )

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": message})

    body = {
        "model": cfg.model,
        "messages": messages,
        "temperature": 0.2,
    }
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        cfg.chat_completions_url(),
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cfg.api_key}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=cfg.timeout_seconds) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        # Do not include request headers/key.
        raise LLMRequestError(f"LLM API lỗi HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise LLMRequestError(f"Không kết nối được LLM API: {exc.reason}") from exc

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LLMRequestError("LLM API trả về JSON không hợp lệ.") from exc

    return {
        "ok": True,
        "provider": cfg.provider,
        "model": payload.get("model") or cfg.model,
        "content": _extract_text(payload),
    }

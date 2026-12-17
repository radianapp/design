"""BYOK / local Ollama Vision LLM client for DESIGN.md qualitative metadata."""

from __future__ import annotations

import base64
import json
import os
import re

import httpx
from pydantic import BaseModel, Field

from radian_design.core.models import CanonicalDesignSystem
from radian_design.extractor.palette import PaletteExtractionResult
from radian_design.storage.config import GlobalConfig

JSON_FENCE_RE = re.compile(r"^```(?:json)?\s*\n(?P<body>.*?)\n```$", re.DOTALL)


class VisionExtractionError(RuntimeError):
    """Raised when Vision AI fails (invalid key, quota, offline Ollama, or bad JSON)."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class VisionMetadata(BaseModel):
    """Structured qualitative metadata returned by Vision AI."""

    name: str = "Extracted Design System"
    atmosphere: str = ""
    font_sans: str = "Inter, system-ui, sans-serif"
    font_mono: str = "JetBrains Mono, ui-monospace, monospace"
    dos: list[str] = Field(default_factory=list)
    donts: list[str] = Field(default_factory=list)


class VisionClient:
    """HTTP client supporting local Ollama and BYOK OpenAI/Anthropic/Gemini vision endpoints."""

    def __init__(
        self,
        config: GlobalConfig,
        *,
        http_client: httpx.Client | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self.config = config
        self._client = http_client or httpx.Client(timeout=timeout_seconds)

    def _resolve_api_key(self) -> str:
        direct = self.config.api_key.strip()
        if direct:
            if direct.upper().startswith("ENV:"):
                env_name = direct[4:].strip()
                val = os.environ.get(env_name, "").strip()
                if not val:
                    raise VisionExtractionError(
                        "MISSING_API_KEY",
                        f"Environment variable {env_name!r} is empty or unset.",
                    )
                return val
            return direct

        ref = self.config.api_key_ref.strip()
        if not ref:
            raise VisionExtractionError(
                "MISSING_API_KEY",
                "API key is not set. Enter an API key in Settings.",
            )
        if ref.startswith(("sk-", "AIza", "gsk_", "xai-")):
            return ref
        api_key = os.environ.get(ref, "").strip()
        if not api_key:
            raise VisionExtractionError(
                "MISSING_API_KEY",
                f"Environment variable {ref!r} is empty or unset.",
            )
        return api_key

    def _openai_v1_url(self, path: str) -> str:
        base = self.config.openai_base_url.strip().rstrip("/")
        if not base or base == "https://api.openai.com/v1":
            ollama_url = self.config.ollama_base_url.strip().rstrip("/")
            if ollama_url and "127.0.0.1" not in ollama_url and "localhost" not in ollama_url:
                base = ollama_url
            else:
                base = "https://api.openai.com/v1"
        if not base.endswith("/v1"):
            base = f"{base}/v1"
        return f"{base}/{path.lstrip('/')}"

    @staticmethod
    def _build_prompt(palette: PaletteExtractionResult) -> str:
        swatch_summary = ", ".join(
            f"{s.hex} ({s.area_ratio * 100:.1f}%, {s.role_hint})" for s in palette.swatches[:6]
        )
        return (
            "Analyze this UI screenshot's visual system "
            "(typography, atmosphere, and layout rules). "
            "Do NOT invent brand logos or copyrighted text. "
            f"Deterministic Pillow palette already extracted: {swatch_summary}. "
            "Respond strictly with JSON containing keys: "
            "name (string), atmosphere (string), font_sans (string), font_mono (string), "
            "dos (list of strings), donts (list of strings)."
        )

    def analyze(self, image_bytes: bytes, palette: PaletteExtractionResult) -> VisionMetadata:
        """Call configured Vision provider and parse structured metadata."""
        b64_image = base64.b64encode(image_bytes).decode("ascii")
        prompt = self._build_prompt(palette)
        provider = self.config.ai_provider

        try:
            if provider == "ollama":
                raw_text = self._call_ollama(b64_image, prompt)
            elif provider == "openai":
                raw_text = self._call_openai(b64_image, prompt)
            elif provider == "anthropic":
                raw_text = self._call_anthropic(b64_image, prompt)
            elif provider == "gemini":
                raw_text = self._call_gemini(b64_image, prompt)
            else:
                raise VisionExtractionError("UNSUPPORTED_PROVIDER", f"Unknown provider: {provider}")
        except httpx.HTTPError as exc:
            raise VisionExtractionError(
                "UNREACHABLE",
                f"Failed to reach {provider} endpoint: {exc}",
            ) from exc

        return self._parse_metadata(raw_text)

    def _call_ollama(self, b64_image: str, prompt: str) -> str:
        url = f"{self.config.ollama_base_url.rstrip('/')}/api/chat"
        resp = self._client.post(
            url,
            json={
                "model": self.config.ai_model,
                "stream": False,
                "format": "json",
                "messages": [{"role": "user", "content": prompt, "images": [b64_image]}],
            },
        )
        self._raise_for_status(resp, "ollama")
        data = resp.json()
        return str(data.get("message", {}).get("content", ""))

    def _call_openai(self, b64_image: str, prompt: str) -> str:
        api_key = self._resolve_api_key()
        resp = self._client.post(
            self._openai_v1_url("chat/completions"),
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": self.config.ai_model,
                "response_format": {"type": "json_object"},
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/png;base64,{b64_image}"},
                            },
                        ],
                    }
                ],
            },
        )
        self._raise_for_status(resp, "openai")
        data = resp.json()
        return str(data["choices"][0]["message"]["content"])

    def _call_anthropic(self, b64_image: str, prompt: str) -> str:
        api_key = self._resolve_api_key()
        resp = self._client.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
            json={
                "model": self.config.ai_model,
                "max_tokens": 1024,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": b64_image,
                                },
                            },
                            {"type": "text", "text": prompt},
                        ],
                    }
                ],
            },
        )
        self._raise_for_status(resp, "anthropic")
        data = resp.json()
        return str(data["content"][0]["text"])

    def _call_gemini(self, b64_image: str, prompt: str) -> str:
        api_key = self._resolve_api_key()
        model = self.config.ai_model
        resp = self._client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": api_key},
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt},
                            {"inline_data": {"mime_type": "image/png", "data": b64_image}},
                        ]
                    }
                ],
                "generationConfig": {"responseMimeType": "application/json"},
            },
        )
        self._raise_for_status(resp, "gemini")
        data = resp.json()
        return str(data["candidates"][0]["content"]["parts"][0]["text"])

    @staticmethod
    def _raise_for_status(resp: httpx.Response, provider: str) -> None:
        if resp.status_code in (401, 403):
            raise VisionExtractionError(
                "AUTH_ERROR",
                f"{provider} authentication failed (HTTP {resp.status_code}). Check your API key.",
            )
        if resp.status_code >= 400:
            raise VisionExtractionError(
                "PROVIDER_ERROR",
                f"{provider} returned HTTP {resp.status_code}: {resp.text[:200]}",
            )

    @staticmethod
    def _parse_metadata(raw_text: str) -> VisionMetadata:
        cleaned = raw_text.strip()
        fence_match = JSON_FENCE_RE.match(cleaned)
        if fence_match:
            cleaned = fence_match.group("body").strip()
        try:
            parsed = json.loads(cleaned)
            return VisionMetadata.model_validate(parsed)
        except Exception as exc:
            raise VisionExtractionError(
                "INVALID_RESPONSE",
                f"Vision AI returned non-JSON or invalid metadata: {exc}",
            ) from exc

    def validate_and_list_models(self) -> tuple[bool, list[str], str]:
        """Validate BYOK/Ollama credentials and fetch available model names."""
        provider = self.config.ai_provider
        try:
            if provider == "ollama":
                url = f"{self.config.ollama_base_url.rstrip('/')}/api/tags"
                resp = self._client.get(url)
                self._raise_for_status(resp, "ollama")
                models = [
                    str(item["name"])
                    for item in resp.json().get("models", [])
                    if isinstance(item, dict) and "name" in item
                ]
                return (True, models, f"Connected to Ollama ({len(models)} model(s) found).")

            api_key = self._resolve_api_key()
            if provider == "openai":
                resp = self._client.get(
                    self._openai_v1_url("models"),
                    headers={"Authorization": f"Bearer {api_key}"},
                )
                self._raise_for_status(resp, "openai")
                all_ids = [
                    str(item["id"])
                    for item in resp.json().get("data", [])
                    if isinstance(item, dict) and "id" in item
                ]
                preferred = [
                    m for m in sorted(all_ids) if m.startswith(("gpt-4", "gpt-5", "o1", "o3", "o4"))
                ]
                models = preferred or sorted(all_ids)[:30]
                return (True, models, f"OpenAI key valid ({len(models)} model(s) loaded).")

            if provider == "anthropic":
                resp = self._client.get(
                    "https://api.anthropic.com/v1/models",
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
                )
                self._raise_for_status(resp, "anthropic")
                models = [
                    str(item["id"])
                    for item in resp.json().get("data", [])
                    if isinstance(item, dict) and "id" in item
                ]
                return (True, models, f"Anthropic key valid ({len(models)} model(s) loaded).")

            if provider == "gemini":
                resp = self._client.get(
                    "https://generativelanguage.googleapis.com/v1beta/models",
                    headers={"x-goog-api-key": api_key},
                )
                self._raise_for_status(resp, "gemini")
                models = [
                    str(item["name"]).removeprefix("models/")
                    for item in resp.json().get("models", [])
                    if isinstance(item, dict) and "name" in item
                ]
                return (True, models, f"Gemini key valid ({len(models)} model(s) loaded).")

            return (False, [], f"Unsupported provider: {provider}")
        except VisionExtractionError as exc:
            return (False, [], str(exc))
        except httpx.HTTPError as exc:
            return (False, [], f"Failed to reach {provider} endpoint: {exc}")

    def _call_text_llm(self, instruction: str) -> str:
        provider = self.config.ai_provider
        try:
            if provider == "ollama":
                url = f"{self.config.ollama_base_url.rstrip('/')}/api/chat"
                resp = self._client.post(
                    url,
                    json={
                        "model": self.config.ai_model,
                        "stream": False,
                        "messages": [{"role": "user", "content": instruction}],
                    },
                )
                self._raise_for_status(resp, "ollama")
                return str(resp.json().get("message", {}).get("content", "")).strip()

            api_key = self._resolve_api_key()
            if provider == "openai":
                resp = self._client.post(
                    self._openai_v1_url("chat/completions"),
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": self.config.ai_model,
                        "messages": [{"role": "user", "content": instruction}],
                    },
                )
                self._raise_for_status(resp, "openai")
                return str(resp.json()["choices"][0]["message"]["content"]).strip()

            if provider == "anthropic":
                resp = self._client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
                    json={
                        "model": self.config.ai_model,
                        "max_tokens": 2048,
                        "messages": [{"role": "user", "content": instruction}],
                    },
                )
                self._raise_for_status(resp, "anthropic")
                return str(resp.json()["content"][0]["text"]).strip()

            if provider == "gemini":
                model = self.config.ai_model
                resp = self._client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    headers={"x-goog-api-key": api_key},
                    json={"contents": [{"parts": [{"text": instruction}]}]},
                )
                self._raise_for_status(resp, "gemini")
                return str(resp.json()["candidates"][0]["content"]["parts"][0]["text"]).strip()

            raise VisionExtractionError("UNSUPPORTED_PROVIDER", f"Unknown provider: {provider}")
        except httpx.HTTPError as exc:
            raise VisionExtractionError(
                "UNREACHABLE",
                f"Failed to reach {provider} endpoint: {exc}",
            ) from exc

    def generate_master_prompt(
        self,
        design: CanonicalDesignSystem,
        *,
        case_study: str = "landing-page",
        mode: str = "light",
    ) -> str:
        """Use configured BYOK/Ollama LLM to craft a rich Master Prompt from DESIGN.md."""
        colors = design.colors.light if mode == "light" else design.colors.dark
        instruction = (
            f"You are a senior UI/UX engineer. Write a detailed, ready-to-paste Master Prompt "
            f"for an AI coding agent to build a complete, responsive {case_study} web page for "
            f"'{design.name}'.\n"
            f"Atmosphere: {design.atmosphere}\n"
            f"Colors ({mode}): primary={colors.primary}, on-primary={colors.on_primary}, "
            f"surface={colors.surface}, on-surface={colors.on_surface}, "
            f"background={colors.background}, border={colors.border}\n"
            f"Typography: display={design.typography.font_display or design.typography.font_sans}, "
            f"body={design.typography.font_sans}, mono={design.typography.font_mono}\n"
            f"Radius (md): {design.tokens.radius.get('md', '8px')}\n"
            f"Do's: {'; '.join(design.guidelines.dos)}\n"
            f"Don'ts: {'; '.join(design.guidelines.donts)}\n"
            "Output concise Markdown sections: Goal, Layout Structure, Visual Tokens, "
            "Responsive Rules, and Do/Don't Guardrails."
        )
        return self._call_text_llm(instruction)

    def generate_live_preview_html(
        self,
        design: CanonicalDesignSystem,
        *,
        case_study: str = "landing-page",
        mode: str = "light",
    ) -> str:
        """Use configured BYOK/Ollama LLM to generate a rich standalone HTML live preview."""
        colors = design.colors.light if mode == "light" else design.colors.dark
        display_font = (design.typography.font_display or design.typography.font_sans).split(",")[0]
        body_font = design.typography.font_sans.split(",")[0]
        instruction = (
            f"Generate a complete, self-contained HTML5 document (<!DOCTYPE html>...</html>) "
            f"with inline <style> for a rich, realistic {case_study.replace('-', ' ')} web page "
            f"for '{design.name}' ({mode} mode).\n"
            f"Atmosphere: {design.atmosphere}\n"
            f"Use Google Fonts '{display_font}' for headings and '{body_font}' for body.\n"
            f"Strictly use these colors: background={colors.background}, "
            f"surface={colors.surface}, on-surface={colors.on_surface}, "
            f"muted={colors.on_surface_variant}, primary={colors.primary}, "
            f"on-primary={colors.on_primary}, border={colors.border}, "
            f"radius={design.tokens.radius.get('md', '8px')}.\n"
            "Include realistic navigation, hero/header, rich interactive-looking cards/tables, "
            "inline SVG icons (no external images), and footer. "
            "Output ONLY raw HTML without markdown fences or explanation."
        )
        raw = self._call_text_llm(instruction)
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()
        return cleaned

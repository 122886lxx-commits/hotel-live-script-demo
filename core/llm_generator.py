from __future__ import annotations

from dataclasses import dataclass

from core.prompt_builder import build_generation_system_prompt, build_generation_user_prompt
from core.qa_prompt_builder import build_qa_system_prompt, build_qa_user_prompt
from core.schemas import ContentConfig, ScriptPlan

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore[assignment]


class LLMGenerationError(RuntimeError):
    pass


@dataclass
class LLMSettings:
    api_key: str | None
    base_url: str | None
    model: str | None


class LLMGenerator:
    def __init__(self, settings: LLMSettings) -> None:
        self.settings = settings
        self.client = self._build_client()

    def is_enabled(self) -> bool:
        return bool(self.client and self.settings.model)

    def generate(self, content_config: ContentConfig, script_plan: ScriptPlan, style_skill: dict) -> str:
        if not self.is_enabled():
            raise LLMGenerationError("LLM not enabled")

        system_prompt = build_generation_system_prompt(style_skill)
        user_prompt = build_generation_user_prompt(content_config.to_dict(), script_plan.to_dict())
        return self._request(system_prompt, user_prompt)

    def generate_qa(self, question_config: dict, qa_plan: dict, style_skill: dict) -> str:
        if not self.is_enabled():
            raise LLMGenerationError("LLM not enabled")

        system_prompt = build_qa_system_prompt(style_skill)
        user_prompt = build_qa_user_prompt(question_config, qa_plan)
        return self._request(system_prompt, user_prompt)

    def _request(self, system_prompt: str, user_prompt: str) -> str:
        errors = []

        try:
            response = self.client.responses.create(  # type: ignore[union-attr]
                model=self.settings.model,
                input=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.8,
            )
            text = (response.output_text or "").strip()
            if text:
                return text
        except Exception as exc:  # pragma: no cover
            errors.append(f"responses:{exc.__class__.__name__}")

        try:
            response = self.client.chat.completions.create(  # type: ignore[union-attr]
                model=self.settings.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.8,
            )
            text = response.choices[0].message.content or ""
            text = text.strip()
            if text:
                return text
        except Exception as exc:  # pragma: no cover
            errors.append(f"chat:{exc.__class__.__name__}")

        raise LLMGenerationError(" / ".join(errors) if errors else "Unknown LLM generation error")

    def _build_client(self) -> OpenAI | None:
        if not self.settings.api_key or OpenAI is None:
            return None
        return OpenAI(api_key=self.settings.api_key, base_url=self.settings.base_url or None)

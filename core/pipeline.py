from __future__ import annotations

from core.llm_generator import LLMGenerationError, LLMGenerator
from core.matcher import HotelMatcher
from core.planner import ScriptPlanner
from core.schemas import build_content_config
from core.template_fallback import TemplateFallback


class ScriptPipeline:
    def __init__(
        self,
        hotels: list[dict],
        style_skill: dict,
        llm_generator: LLMGenerator,
    ) -> None:
        self.matcher = HotelMatcher(hotels)
        self.planner = ScriptPlanner()
        self.template_fallback = TemplateFallback()
        self.style_skill = style_skill
        self.llm_generator = llm_generator

    def run(self, hotel_query: str, duration: str, style_intensity: str) -> dict:
        matched = self.matcher.match(hotel_query)
        if not matched:
            return {
                "ok": False,
                "error": "没找到匹配酒店。请尝试全名、别名，或更接近的关键词。",
            }

        hotel = matched["hotel"]
        content_config = build_content_config(
            hotel=hotel,
            duration=duration,
            style_intensity=style_intensity,
        )
        script_plan = self.planner.build_plan(content_config)

        output_channel = "模板保底"
        llm_error = ""
        final_script = ""

        if self.llm_generator.is_enabled():
            try:
                final_script = self.llm_generator.generate(
                    content_config=content_config,
                    script_plan=script_plan,
                    style_skill=self.style_skill,
                )
                output_channel = "LLM 改写"
            except LLMGenerationError as exc:
                llm_error = str(exc)
                final_script = self.template_fallback.generate(content_config, script_plan)
                output_channel = "模板保底（LLM失败自动降级）"
        else:
            final_script = self.template_fallback.generate(content_config, script_plan)
            output_channel = "模板保底（未配置API）"

        return {
            "ok": True,
            "match": {
                "name": hotel["name"],
                "city": hotel["city"],
                "business_positioning": hotel["business_positioning"],
                "audience": hotel.get("audience", []),
                "match_type": matched["match_type"],
                "score": matched["score"],
            },
            "output_channel": output_channel,
            "api_enabled": self.llm_generator.is_enabled(),
            "llm_error": llm_error,
            "content_config": content_config.to_dict(),
            "script_plan": script_plan.to_dict(),
            "final_script": final_script,
        }

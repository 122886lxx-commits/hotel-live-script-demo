from __future__ import annotations

from core.knowledge_helpers import build_question_config
from core.llm_generator import LLMGenerationError, LLMGenerator
from core.matcher import HotelMatcher
from core.qa_planner import QAPlanner
from core.qa_template_fallback import QATemplateFallback
from core.question_router import QuestionRouter


class QAPipeline:
    def __init__(
        self,
        hotels: list[dict],
        qa_style_skill: dict,
        llm_generator: LLMGenerator,
    ) -> None:
        self.hotels = hotels
        self.matcher = HotelMatcher(hotels)
        self.router = QuestionRouter()
        self.planner = QAPlanner()
        self.fallback = QATemplateFallback()
        self.qa_style_skill = qa_style_skill
        self.llm_generator = llm_generator

    def run(self, hotel_query: str, question_text: str, answer_length: str, style_intensity: str) -> dict:
        matched = self.matcher.match(hotel_query)
        if not matched:
            return {"ok": False, "error": "酒店未匹配到，请检查酒店名称。"}
        if not question_text.strip():
            return {"ok": False, "error": "请先输入问题。"}

        hotel = matched["hotel"]
        route = self.router.route(question_text)
        question_config = build_question_config(
            question_text=question_text,
            question_type=route["question_type"],
            hotel=hotel,
            answer_length=answer_length,
            style_intensity=style_intensity,
            all_hotels=self.hotels,
        )
        qa_plan = self.planner.build_plan(question_config)

        llm_error = ""
        output_channel = "模板保底"
        final_answer = ""

        if self.llm_generator.is_enabled():
            try:
                final_answer = self.llm_generator.generate_qa(
                    question_config=question_config,
                    qa_plan=qa_plan,
                    style_skill=self.qa_style_skill,
                )
                output_channel = "LLM 改写"
            except LLMGenerationError as exc:
                llm_error = str(exc)
                final_answer = self.fallback.generate(question_config, qa_plan)
                output_channel = "模板保底（LLM失败自动降级）"
        else:
            final_answer = self.fallback.generate(question_config, qa_plan)
            output_channel = "模板保底（未配置API）"

        return {
            "ok": True,
            "hotel_name": hotel["name"],
            "city": hotel["city"],
            "match_type": matched["match_type"],
            "match_score": matched["score"],
            "question_type": route["question_type"],
            "output_channel": output_channel,
            "llm_error": llm_error,
            "question_config": question_config,
            "qa_plan": qa_plan,
            "final_answer": final_answer,
        }

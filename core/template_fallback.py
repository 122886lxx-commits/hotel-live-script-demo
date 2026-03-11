from __future__ import annotations

from core.schemas import ContentConfig, ScriptPlan


class TemplateFallback:
    def generate(self, content_config: ContentConfig, script_plan: ScriptPlan) -> str:
        lines: list[str] = [script_plan.opening.raw_line]

        section_connectors = {
            "positioning": "先看定位，",
            "location_value": "再看地段，",
            "experience_memory": "再补一个住感，",
            "package_value": "价格和权益这块，",
            "urgency": "下单节奏上，",
            "audience_close": "最后落到人群，",
        }

        for section in sorted(script_plan.structure, key=lambda x: x.priority):
            connector = section_connectors.get(section.section_id, "")
            lines.append(f"{connector}{section.raw_content}。")

        lines.append(f"{script_plan.close.raw_line}")
        if content_config.output_controls.duration == "30秒":
            # Keep a shorter fallback for short-form demo.
            short_lines = lines[:4] + [lines[-1]]
            return self._clean(" ".join(short_lines))

        return self._clean(" ".join(lines))

    @staticmethod
    def _clean(text: str) -> str:
        return " ".join(text.split()).replace("。。", "。")

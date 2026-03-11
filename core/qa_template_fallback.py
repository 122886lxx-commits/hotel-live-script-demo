from __future__ import annotations


class QATemplateFallback:
    def generate(self, question_config: dict, qa_plan: dict) -> str:
        question_type = qa_plan["question_type"]
        sections = qa_plan["structure"]

        connector_map = {
            "direct_answer": "这个问题我直接回答你，",
            "value_expand": "再补一层，",
            "experience_link": "再说人话一点，",
            "light_conversion": "最后轻轻收一下，",
        }
        if question_type == "trust_risk":
            connector_map["direct_answer"] = "你这个顾虑很正常，我先直接答你，"

        lines = []
        for section in sections:
            prefix = connector_map.get(section["section_id"], "")
            lines.append(f"{prefix}{section['raw_content']}")
        lines.append(qa_plan["close"]["raw_line"])

        text = " ".join(lines)
        text = " ".join(text.split())
        return text.replace("。。", "。")

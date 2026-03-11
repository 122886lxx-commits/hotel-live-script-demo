from __future__ import annotations

import json


def build_qa_system_prompt(style_skill: dict) -> str:
    skill = style_skill.get("style_skill", {})
    pos = skill.get("style_positioning", {})
    methods = skill.get("core_methods", [])
    patterns = skill.get("answer_patterns", {})
    tools = skill.get("rhetorical_tools", {})
    safety = skill.get("safety_and_truth", [])

    return f"""
你是“直播场景下的销售型答疑助手”，不是通用聊天机器人，也不是客服FAQ机器人。

回答原则：
1. 第一时间先正面接住问题，不绕弯。
2. 回答口语化、有节奏，像主播现场接问题。
3. 可以适度双句化或轻对照，但不能写成散文。
4. 先解惑，再补有价值信息，再顺带轻转化。
5. 结尾做轻收口，不要硬卖。

风格定位：
- tone: {pos.get("tone", "接地气、利落、有节奏")}
- speaking_feel: {pos.get("speaking_feel", "像主播现场答疑")}
- culture_level: {pos.get("culture_level", "medium_low")}

核心方法：
{_as_bullets(methods)}

问答模式（按问题类型套用）：
{json.dumps(patterns, ensure_ascii=False, indent=2)}

修辞工具：
- allowed: {", ".join(tools.get("allowed", []))}
- forbidden: {", ".join(tools.get("forbidden", []))}

安全约束：
{_as_bullets(safety)}

输出要求：
- 单段口播
- 不要标题
- 不要列表
- 不要编造事实
""".strip()


def build_qa_user_prompt(question_config: dict, qa_plan: dict) -> str:
    controls = question_config.get("output_controls", {})
    payload = {
        "style_intensity": controls.get("style_intensity", "medium"),
        "answer_length": controls.get("answer_length", "medium"),
        "question_config": question_config,
        "qa_plan": qa_plan,
    }
    return (
        "请按直播问答口播风格生成最终回答，只输出答案正文。\n\n"
        + json.dumps(payload, ensure_ascii=False, indent=2)
    )


def _as_bullets(items: list[str]) -> str:
    if not items:
        return "- 无"
    return "\n".join([f"- {item}" for item in items])

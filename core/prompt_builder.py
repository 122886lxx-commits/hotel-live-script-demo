from __future__ import annotations

import json


def build_generation_system_prompt(style_skill: dict) -> str:
    style = style_skill.get("style_skill", {})
    positioning = style.get("style_positioning", {})
    methods = style.get("core_methods", [])
    rewrite_rules = style.get("rewrite_rules", {})
    safety = style.get("safety_and_truth", [])
    tools = style.get("rhetorical_tools", {})

    return f"""
你是酒店直播口播改写助手。请把输入的“内容配置层 + 话术规划层”改写成一段主播口播。

风格要求：
- 基调：{positioning.get("tone", "接地气、有节奏、有一点文化感")}
- 说话体感：{positioning.get("speaking_feel", "像主播在说人话")}
- 文气等级：{positioning.get("culture_level", "medium")}，必须保持白话可懂

核心方法（必须执行）：
{_as_bullets(methods)}

改写规则（必须执行）：
opening:
{_as_bullets(rewrite_rules.get("opening", []))}
body:
{_as_bullets(rewrite_rules.get("body", []))}
closing:
{_as_bullets(rewrite_rules.get("closing", []))}

修辞工具：
- 允许：{", ".join(tools.get("allowed", []))}
- 禁止：{", ".join(tools.get("forbidden", []))}

安全与事实要求（硬约束）：
{_as_bullets(safety)}

另外要求：
1. 金句后面必须接一句人话解释。
2. 不得编造任何未给事实。
3. 禁止“顶奢、天花板、闭眼冲”等夸张词。
4. 结尾必须明确：适合谁、为什么值、为什么现在可以买。
5. 输出仅一段口播，不要标题，不要列表。
""".strip()


def build_generation_user_prompt(content_config: dict, script_plan: dict) -> str:
    output_controls = content_config.get("output_controls", {})
    payload = {
        "style_intensity": output_controls.get("style_intensity", "medium"),
        "duration": output_controls.get("duration", "60秒"),
        "content_config": content_config,
        "script_plan": script_plan,
    }
    return (
        "请基于以下输入生成最终口播，不要输出解释。\n\n"
        + json.dumps(payload, ensure_ascii=False, indent=2)
    )


def _as_bullets(items: list[str]) -> str:
    if not items:
        return "- 无"
    return "\n".join([f"- {item}" for item in items])

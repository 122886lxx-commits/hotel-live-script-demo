from __future__ import annotations

from core.question_router import QuestionRouter


def build_related_product(hotel: dict) -> dict:
    return {
        "hotel_name": hotel["name"],
        "city": hotel["city"],
        "business_positioning": hotel["business_positioning"],
        "brand_tone": hotel["brand_tone"],
        "location": hotel["location"],
        "experience_points": hotel.get("experience_points", []),
        "package_info": hotel.get("package_info", {}),
        "urgency": hotel.get("urgency", {}),
        "audience": hotel.get("audience", []),
    }


def build_question_config(
    question_text: str,
    question_type: str,
    hotel: dict,
    answer_length: str,
    style_intensity: str,
    all_hotels: list[dict],
) -> dict:
    compare_target = extract_compare_target(question_text, all_hotels, hotel["name"])
    base_must_not_say = hotel.get("must_not_say", [])
    qa_safety = [
        "不要编造未提供事实",
        "不要虚构额外权益",
        "不要夸张承诺",
    ]
    if question_type == "location":
        qa_safety.append("不要编造步行时间")

    router_intent = QuestionRouter.INTENT_MAP.get(question_type, QuestionRouter.INTENT_MAP["generic_consult"])
    return {
        "question_text": question_text,
        "question_type": question_type,
        "user_intent": router_intent,
        "related_product": build_related_product(hotel),
        "output_controls": {
            "answer_length": "short" if answer_length == "short" else "medium",
            "style_intensity": style_intensity if style_intensity in {"light", "medium", "high"} else "medium",
            "goal": "直播答疑+轻转化",
        },
        "must_not_say": list(dict.fromkeys(base_must_not_say + qa_safety)),
        "compare_target": compare_target,
    }


def extract_compare_target(question_text: str, all_hotels: list[dict], current_hotel_name: str) -> str:
    normalized = _normalize(question_text)
    for hotel in all_hotels:
        if hotel["name"] == current_hotel_name:
            continue
        candidates = [hotel["name"], *hotel.get("aliases", [])]
        for candidate in candidates:
            if _normalize(candidate) and _normalize(candidate) in normalized:
                return hotel["name"]
    return ""


def _normalize(text: str) -> str:
    return "".join(text.lower().split())

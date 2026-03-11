from __future__ import annotations


class QuestionRouter:
    INTENT_MAP = {
        "location": "想确认位置是否方便",
        "room": "想确认房型和入住人数是否合适",
        "price_value": "想判断价格是否值得",
        "rights": "想了解具体包含权益",
        "stock_urgency": "想确认是否需要现在下单",
        "audience_fit": "想判断是否适合自己或同行人",
        "compare": "想做横向对比后决策",
        "trust_risk": "担心踩坑或宣传与实际不符",
        "travel_scenario": "想确认旅行场景适配度",
        "brand_quality": "想了解品牌调性和品质稳定性",
        "generic_consult": "希望先获得一个可决策的建议",
    }

    RULES = [
        ("compare", ["比", "对比", "怎么选", "哪个好"]),
        ("trust_risk", ["踩坑", "照骗", "会不会旧", "靠谱吗", "翻车", "会不会一般"]),
        ("stock_urgency", ["今天", "现在买", "先下单", "库存", "抢", "锁房"]),
        ("rights", ["权益", "包含", "包早餐", "送", "赠", "含什么"]),
        ("price_value", ["值吗", "划算", "性价比", "贵不贵", "便宜", "值不值"]),
        ("room", ["房型", "几个人", "住几人", "几张床", "床型", "带孩子"]),
        ("travel_scenario", ["第一次来", "第一次去", "初次来", "旅游住", "行程"]),
        ("audience_fit", ["适合", "情侣", "亲子", "出差", "家庭", "带父母"]),
        ("brand_quality", ["品牌", "调性", "品质", "档次", "风格"]),
        ("location", ["离", "近吗", "方便吗", "顺不顺", "到外滩", "到地铁", "位置"]),
    ]

    def route(self, question_text: str) -> dict:
        normalized = self._normalize(question_text)
        for question_type, keywords in self.RULES:
            if self._contains_any(normalized, keywords):
                return {
                    "question_type": question_type,
                    "user_intent": self.INTENT_MAP[question_type],
                }
        return {
            "question_type": "generic_consult",
            "user_intent": self.INTENT_MAP["generic_consult"],
        }

    @staticmethod
    def _contains_any(text: str, keywords: list[str]) -> bool:
        return any(keyword in text for keyword in keywords)

    @staticmethod
    def _normalize(text: str) -> str:
        return "".join(text.lower().split())

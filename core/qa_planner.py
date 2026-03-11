from __future__ import annotations


class QAPlanner:
    def build_plan(self, question_config: dict) -> dict:
        question_type = question_config["question_type"]
        related = question_config["related_product"]

        if question_type == "location":
            return self._plan_location(question_config, related)
        if question_type == "room":
            return self._plan_room(question_config, related)
        if question_type == "price_value":
            return self._plan_price_value(question_config, related)
        if question_type == "rights":
            return self._plan_rights(question_config, related)
        if question_type == "stock_urgency":
            return self._plan_stock(question_config, related)
        if question_type == "audience_fit":
            return self._plan_audience(question_config, related)
        if question_type == "travel_scenario":
            return self._plan_travel(question_config, related)
        if question_type == "compare":
            return self._plan_compare(question_config, related)
        if question_type == "trust_risk":
            return self._plan_trust(question_config, related)
        if question_type == "brand_quality":
            return self._plan_brand(question_config, related)
        return self._plan_generic(question_config, related)

    def _plan_location(self, cfg: dict, related: dict) -> dict:
        loc = related["location"]
        return self._pack(
            question_type="location",
            answer_goal="先解决位置顾虑，再带出地段价值",
            core_claim=f"这家店的位置是它很大的价值点，核心在{loc['district']}{loc['area']}这条动线上。",
            structure=[
                {
                    "section_id": "direct_answer",
                    "purpose": "先正面回答",
                    "raw_content": f"这个问题先正面答你，位置是方便的，就在{loc['district']}{loc['area']}。",
                },
                {
                    "section_id": "value_expand",
                    "purpose": "把方便具体化",
                    "raw_content": f"{loc['transport_summary']}，步行可到{self._join(loc.get('walkable_points', []), '、')}。",
                },
                {
                    "section_id": "experience_link",
                    "purpose": "把位置和体验感连接起来",
                    "raw_content": f"如果你是{self._join(related.get('audience', [])[:2], '、')}，这种地段会更省事。",
                },
                {
                    "section_id": "light_conversion",
                    "purpose": "轻度转化",
                    "raw_content": "本来就想住外滩周边的话，这种地段+权益组合可以优先看。",
                },
            ],
            close_line="所以这家店的优势不只在房间，而是把外滩这件事住得更顺。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_room(self, cfg: dict, related: dict) -> dict:
        points = related.get("experience_points", [])
        return self._pack(
            question_type="room",
            answer_goal="先回答住感，再落到适配人群",
            core_claim="这家店的住感重点是精致、稳定、不浮夸。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": "房型上它更偏精致舒适路线，不是靠堆料取胜。"},
                {"section_id": "value_expand", "purpose": "补充细节", "raw_content": self._join(points[:2], "，") or "从当前配置看，住感走的是稳定舒适风格。"},
                {"section_id": "experience_link", "purpose": "连接使用场景", "raw_content": f"如果你更看重住得顺、不折腾，这种配置会更适配。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "整体不是花哨型，但属于住了不后悔那种。"},
            ],
            close_line="所以它不是噱头型房间，而是住感稳定、适配面更广。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_price_value(self, cfg: dict, related: dict) -> dict:
        package = related.get("package_info", {})
        benefits = self._join(package.get("benefits", []), "、")
        return self._pack(
            question_type="price_value",
            answer_goal="先判断值不值，再拆价格和权益",
            core_claim="值不值要看组合，不是单看一个数字。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": "值不值我给你直说，这单更像是组合值，不是单点低价。"},
                {
                    "section_id": "value_expand",
                    "purpose": "拆价格和权益",
                    "raw_content": f"{package.get('price_text', '这次价格')}，{package.get('value_judgement', '重点看整体权益')}，包含{benefits}。",
                },
                {
                    "section_id": "experience_link",
                    "purpose": "连接体验",
                    "raw_content": "价格顺眼只是第一层，真正加分在于地段、住感和权益放在一起更完整。",
                },
                {
                    "section_id": "light_conversion",
                    "purpose": "轻转化",
                    "raw_content": "如果你本来就打算住这片区，这种组合更值得优先锁。",
                },
            ],
            close_line="所以这单不是便宜就完了，而是算下来更值。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_rights(self, cfg: dict, related: dict) -> dict:
        package = related.get("package_info", {})
        benefits = self._join(package.get("benefits", []), "、")
        return self._pack(
            question_type="rights",
            answer_goal="先列清权益，再解释实际价值",
            core_claim="权益要看能不能真实省事、省钱、省心。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": f"权益这块我给你列清楚，当前包含{benefits}。"},
                {"section_id": "value_expand", "purpose": "解释价值", "raw_content": "这些权益的价值在于把入住成本和流程都压得更顺。"},
                {"section_id": "experience_link", "purpose": "连接场景", "raw_content": "对短住和周末行程来说，这类权益比单纯降价更实用。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "所以这单看点不止价格，是组合权益更完整。"},
            ],
            close_line="所以你看这单，不只是含什么，而是这些权益能不能真正用上。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_stock(self, cfg: dict, related: dict) -> dict:
        urgency = related.get("urgency", {})
        return self._pack(
            question_type="stock_urgency",
            answer_goal="先解释为什么建议现在看，再给理性提醒",
            core_claim="节奏建议来自库存不确定性，不是硬恐吓。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": "建议今天看的原因很简单，不是制造焦虑，是库存节奏确实会动。"},
                {
                    "section_id": "value_expand",
                    "purpose": "补事实依据",
                    "raw_content": f"从这次配置看，{urgency.get('reason', '热门日期库存波动更快')}。",
                },
                {
                    "section_id": "experience_link",
                    "purpose": "连接决策成本",
                    "raw_content": f"{urgency.get('suggested_action', '有确定计划建议尽早锁房')}，这样你后面不用为日期反复改计划。",
                },
                {
                    "section_id": "light_conversion",
                    "purpose": "轻转化",
                    "raw_content": "如果你行程已定，早点锁反而更稳。",
                },
            ],
            close_line="所以这里不是催你冲，是提醒你把喜欢的日期先守住。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_audience(self, cfg: dict, related: dict) -> dict:
        audience = related.get("audience", [])
        return self._pack(
            question_type="audience_fit",
            answer_goal="先给适配结论，再给场景解释",
            core_claim="适不适合要看出行场景，不是看噱头。",
            structure=[
                {
                    "section_id": "direct_answer",
                    "purpose": "先正面回答",
                    "raw_content": f"适不适合我先给结论，这家更适合{self._join(audience[:2], '、')}。",
                },
                {
                    "section_id": "value_expand",
                    "purpose": "解释为什么",
                    "raw_content": f"因为它是{related.get('business_positioning', '这个定位')}，地段和住感都偏省心。",
                },
                {
                    "section_id": "experience_link",
                    "purpose": "连接用户收益",
                    "raw_content": "对不想折腾的人来说，这种组合更稳，踩坑概率更低。",
                },
                {
                    "section_id": "light_conversion",
                    "purpose": "轻转化",
                    "raw_content": "如果你对这类场景有需求，这单可以放到优先看列表里。",
                },
            ],
            close_line="所以它不是全人群通吃，但对目标场景是匹配的。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_travel(self, cfg: dict, related: dict) -> dict:
        return self._pack(
            question_type="travel_scenario",
            answer_goal="先判断初次旅行是否适配，再说明省事点",
            core_claim="第一次来城市更需要动线顺、体验稳的酒店。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": "第一次来这个城市，住这家是合适的，动线和体验都比较友好。"},
                {"section_id": "value_expand", "purpose": "解释原因", "raw_content": f"位置在{related['location']['district']}{related['location']['area']}，{related['location'].get('transport_summary', '')}。"},
                {"section_id": "experience_link", "purpose": "连接用户场景", "raw_content": "你不用把时间花在换点位和折腾交通上，住和逛可以连起来。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "如果这次是城市首刷，这种省事型选择会更稳。"},
            ],
            close_line="所以首次来玩，先把住得顺这件事解决，体验会明显更好。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_compare(self, cfg: dict, related: dict) -> dict:
        target = cfg.get("compare_target", "")
        target_text = f"和{target}比" if target else "和同区域设计酒店比"
        return self._pack(
            question_type="compare",
            answer_goal="先给选择逻辑，再给分流建议",
            core_claim="比酒店不是比单点，是看你更看重地段、调性还是权益组合。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": f"{target_text}怎么选，先看你的主需求。"},
                {
                    "section_id": "value_expand",
                    "purpose": "给判断维度",
                    "raw_content": f"这家的优势是{related.get('business_positioning', '定位清晰')}，同时权益组合更偏实用。",
                },
                {"section_id": "experience_link", "purpose": "连接人群", "raw_content": "如果你更看重住感稳定和出行顺，这家优先级会更高。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "确定需求后再下单，命中率会更高。"},
            ],
            close_line="所以别硬比高低，按场景选，才是最稳的答案。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_trust(self, cfg: dict, related: dict) -> dict:
        return self._pack(
            question_type="trust_risk",
            answer_goal="先消除顾虑，再给保守可信的判断",
            core_claim="风险问题先讲边界，再讲可验证事实。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": "你担心踩坑这个问题很正常，我先给你保守结论：这家更偏稳，不是噱头型。"},
                {"section_id": "value_expand", "purpose": "给事实依据", "raw_content": f"从这次配置看，它的重点是{related.get('brand_tone', '住感稳定')}，而且卖点是可落地的。"},
                {"section_id": "experience_link", "purpose": "连接用户风险", "raw_content": "如果你怕照骗，优先看它这种地段和权益都写得清楚的组合，会更安心。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "不是说完美无缺，但整体更像稳妥选项。"},
            ],
            close_line="所以这单不是靠吹出来的，更像把该给的都讲清楚了。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_brand(self, cfg: dict, related: dict) -> dict:
        return self._pack(
            question_type="brand_quality",
            answer_goal="先回答调性，再补品质稳定度",
            core_claim="品牌调性决定体验预期，稳定度决定值不值得住。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": f"品牌和调性这块，它是{related.get('brand_tone', '风格明确')}这一路。"},
                {"section_id": "value_expand", "purpose": "补稳定度", "raw_content": f"定位上是{related.get('business_positioning', '城市酒店')}，整体不是花哨路线。"},
                {"section_id": "experience_link", "purpose": "连接住感", "raw_content": "如果你希望住感稳定、风格统一，这种品牌调性会更可预期。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "对重视稳妥体验的人，这类产品更值得优先看。"},
            ],
            close_line="所以它的价值不在噱头，而在调性和稳定度是对齐的。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _plan_generic(self, cfg: dict, related: dict) -> dict:
        return self._pack(
            question_type="generic_consult",
            answer_goal="先接住问题，再给可决策信息",
            core_claim="先把关键问题回答清楚，再帮你缩小选择范围。",
            structure=[
                {"section_id": "direct_answer", "purpose": "先正面回答", "raw_content": "这个问题我先给你一个直接结论：这家更偏稳妥、省心的选择。"},
                {"section_id": "value_expand", "purpose": "补关键事实", "raw_content": f"它的定位是{related.get('business_positioning', '')}，同时地段和体验都比较均衡。"},
                {"section_id": "experience_link", "purpose": "连接用户收益", "raw_content": "如果你想少踩坑、少折腾，这种组合更容易满足预期。"},
                {"section_id": "light_conversion", "purpose": "轻转化", "raw_content": "可以先放到优先看名单里，再结合你日期决定。"},
            ],
            close_line="所以先别急着比最便宜，先看值不值和适不适配。",
            answer_length=cfg["output_controls"]["answer_length"],
        )

    def _pack(
        self,
        question_type: str,
        answer_goal: str,
        core_claim: str,
        structure: list[dict],
        close_line: str,
        answer_length: str,
    ) -> dict:
        trimmed = structure[:3] if answer_length == "short" else structure[:4]
        return {
            "question_type": question_type,
            "answer_goal": answer_goal,
            "core_claim": core_claim,
            "structure": trimmed,
            "close": {
                "close_goal": "回答完后顺带种草",
                "raw_line": close_line,
            },
        }

    @staticmethod
    def _join(items: list[str], delimiter: str) -> str:
        return delimiter.join([item for item in items if item])

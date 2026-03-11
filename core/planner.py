from __future__ import annotations

from core.schemas import ContentConfig, PlanClose, PlanOpening, PlanSection, ScriptPlan


class ScriptPlanner:
    def build_plan(self, content_config: ContentConfig) -> ScriptPlan:
        sections: list[PlanSection] = []

        sections.append(
            PlanSection(
                section_id="positioning",
                purpose="快速定性",
                priority=1,
                raw_content=content_config.business_positioning,
            )
        )

        location = content_config.location
        location_line = (
            f"{location.district}{location.area}，{location.transport_summary}，"
            f"步行可到{self._join(location.walkable_points, '、')}"
        )
        sections.append(
            PlanSection(
                section_id="location_value",
                purpose="建立地段价值",
                priority=2,
                raw_content=location_line,
            )
        )

        experience_line = self._build_experience_line(content_config)
        sections.append(
            PlanSection(
                section_id="experience_memory",
                purpose="讲住进去后的体感和记忆点",
                priority=3,
                raw_content=experience_line,
            )
        )

        package_line = self._build_package_line(content_config)
        if package_line:
            sections.append(
                PlanSection(
                    section_id="package_value",
                    purpose="把购买理由讲实",
                    priority=4,
                    raw_content=package_line,
                )
            )

        urgency_line = self._build_urgency_line(content_config)
        if urgency_line:
            sections.append(
                PlanSection(
                    section_id="urgency",
                    purpose="建立下单节奏",
                    priority=5,
                    raw_content=urgency_line,
                )
            )

        sections.append(
            PlanSection(
                section_id="audience_close",
                purpose="告诉用户谁适合买",
                priority=6,
                raw_content=f"适合{self._join(content_config.audience, '、')}",
            )
        )

        opening = PlanOpening(
            opening_type="反常识钩子",
            raw_line=f"住{content_config.city}的酒店，别一上来只盯着便宜不便宜。",
        )
        close = PlanClose(
            close_goal="成交收口",
            raw_line=self._build_close_line(content_config, bool(package_line)),
        )

        core_claim = self._build_core_claim(content_config, bool(package_line))
        return ScriptPlan(core_claim=core_claim, opening=opening, structure=sections, close=close)

    def _build_core_claim(self, content_config: ContentConfig, has_package: bool) -> str:
        if has_package:
            return "这单值，不只是价格顺眼，而是地段、体验和权益都对得上"
        return "这单值，核心是地段和住感对得上，不靠虚构权益"

    def _build_experience_line(self, content_config: ContentConfig) -> str:
        points = content_config.experience_points[:3]
        if not points:
            return "体验层面主打稳定住感，不做浮夸堆料"
        return self._join(points, "，")

    def _build_package_line(self, content_config: ContentConfig) -> str:
        package = content_config.package_info
        if not package.price_text and not package.benefits:
            return ""
        benefit_text = self._join(package.benefits, "、")
        if package.price_text and benefit_text:
            return f"{package.price_text}，{package.value_judgement}，含{benefit_text}"
        if package.price_text:
            return f"{package.price_text}，{package.value_judgement}"
        return f"权益包含{benefit_text}"

    def _build_urgency_line(self, content_config: ContentConfig) -> str:
        urgency = content_config.urgency
        if not urgency.reason:
            return ""
        action = urgency.suggested_action or "建议尽早下单"
        return f"{urgency.reason}，{action}"

    def _build_close_line(self, content_config: ContentConfig, has_package: bool) -> str:
        audience_line = self._join(content_config.audience, "、")
        if has_package:
            return f"这单值得买，不只是便宜，而是整体住下来更值得，适合{audience_line}。"
        return f"这单值得看，核心是地段和住感不拧巴，适合{audience_line}。"

    @staticmethod
    def _join(items: list[str], delimiter: str) -> str:
        return delimiter.join([item for item in items if item])

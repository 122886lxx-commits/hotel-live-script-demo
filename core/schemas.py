from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal


DurationLiteral = Literal["30秒", "60秒"]
StyleIntensityLiteral = Literal["light", "medium", "high"]


@dataclass
class LocationInfo:
    district: str
    area: str
    walkable_points: list[str] = field(default_factory=list)
    transport_summary: str = ""


@dataclass
class PackageInfo:
    price_text: str = ""
    value_judgement: str = ""
    benefits: list[str] = field(default_factory=list)


@dataclass
class UrgencyInfo:
    level: str = "low"
    reason: str = ""
    suggested_action: str = ""


@dataclass
class OutputControls:
    duration: DurationLiteral = "60秒"
    channel: str = "直播口播"
    goal: str = "成交"
    style_intensity: StyleIntensityLiteral = "medium"


@dataclass
class ContentConfig:
    hotel_name: str
    city: str
    business_positioning: str
    brand_tone: str
    location: LocationInfo
    experience_points: list[str]
    package_info: PackageInfo
    urgency: UrgencyInfo
    audience: list[str]
    output_controls: OutputControls
    must_not_say: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class PlanOpening:
    opening_type: str
    raw_line: str


@dataclass
class PlanSection:
    section_id: str
    purpose: str
    priority: int
    raw_content: str


@dataclass
class PlanClose:
    close_goal: str
    raw_line: str


@dataclass
class ScriptPlan:
    core_claim: str
    opening: PlanOpening
    structure: list[PlanSection]
    close: PlanClose

    def to_dict(self) -> dict:
        return asdict(self)


def build_content_config(hotel: dict, duration: str, style_intensity: str) -> ContentConfig:
    return ContentConfig(
        hotel_name=hotel["name"],
        city=hotel["city"],
        business_positioning=hotel["business_positioning"],
        brand_tone=hotel["brand_tone"],
        location=LocationInfo(
            district=hotel["location"]["district"],
            area=hotel["location"]["area"],
            walkable_points=hotel["location"].get("walkable_points", []),
            transport_summary=hotel["location"].get("transport_summary", ""),
        ),
        experience_points=hotel.get("experience_points", []),
        package_info=PackageInfo(
            price_text=hotel.get("package_info", {}).get("price_text", ""),
            value_judgement=hotel.get("package_info", {}).get("value_judgement", ""),
            benefits=hotel.get("package_info", {}).get("benefits", []),
        ),
        urgency=UrgencyInfo(
            level=hotel.get("urgency", {}).get("level", "low"),
            reason=hotel.get("urgency", {}).get("reason", ""),
            suggested_action=hotel.get("urgency", {}).get("suggested_action", ""),
        ),
        audience=hotel.get("audience", []),
        output_controls=OutputControls(
            duration="30秒" if duration == "30秒" else "60秒",
            channel="直播口播",
            goal="成交",
            style_intensity=_normalize_style_intensity(style_intensity),
        ),
        must_not_say=hotel.get("must_not_say", []),
    )


def _normalize_style_intensity(style_intensity: str) -> StyleIntensityLiteral:
    if style_intensity in {"light", "medium", "high"}:
        return style_intensity  # type: ignore[return-value]
    return "medium"

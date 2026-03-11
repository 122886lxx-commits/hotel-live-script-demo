from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class Settings:
    openai_api_key: str | None
    openai_base_url: str | None
    openai_model: str


def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_base_url=os.getenv("OPENAI_BASE_URL"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    )


def get_project_paths(base_dir: Path) -> dict[str, Path]:
    data_dir = base_dir / "data"
    return {
        "hotels_json": data_dir / "hotels.json",
        "content_config_example_yaml": data_dir / "content_config_example.yaml",
        "style_skill_yaml": data_dir / "style_skill_daerge.yaml",
        "qa_examples_yaml": data_dir / "qa_examples.yaml",
        "style_skill_qa_yaml": data_dir / "style_skill_daerge_qa.yaml",
    }

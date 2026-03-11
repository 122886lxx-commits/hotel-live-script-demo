from __future__ import annotations

import json
from pathlib import Path

import yaml


def load_json(path: Path) -> dict | list:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def to_pretty_json(data: dict | list) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)

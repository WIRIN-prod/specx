import json
import os
from dataclasses import dataclass

QUESTION_LEVELS = ("minimal", "balanced", "full")
ROLES = ("planner", "executor", "verifier")


class SettingsError(Exception):
    pass


@dataclass
class Settings:
    question_level: str
    planner: str
    executor: str
    verifier: str


def load_settings(path):
    if not os.path.isfile(path):
        raise SettingsError(f"SpecX settings not found at {path}. Run SpecX init.")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise SettingsError(f"SpecX settings are not valid JSON: {e}")

    if not isinstance(data, dict):
        raise SettingsError("SpecX settings must be a JSON object.")

    models = data.get("models")
    if not isinstance(models, dict):
        raise SettingsError("models must be a JSON object.")

    level = data.get("question_level")
    if level not in QUESTION_LEVELS:
        raise SettingsError("question_level must be minimal, balanced, or full.")

    for role in ROLES:
        if role not in models:
            raise SettingsError(f"models.{role} is required.")
        if not isinstance(models[role], str):
            raise SettingsError(f"models.{role} must be a string.")
        if not models[role].strip():
            raise SettingsError(f"models.{role} must not be empty.")

    return Settings(level, models["planner"], models["executor"], models["verifier"])

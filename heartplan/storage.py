"""Persistent storage for HeartPlan data."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List
import json
import os
from datetime import datetime


DEFAULT_DATA_PATH = Path(os.environ.get("HEARTPLAN_STORAGE", "heartplan_data.json"))


@dataclass
class Goal:
    title: str
    focus_area: str
    motivation: str
    created_at: str


@dataclass
class Reflection:
    date: str
    situation: str
    feelings: str
    standout_moments: str
    energy_level: int
    clarity_score: int
    tags: List[str]
    ai_summary: str
    tone: str


class HeartPlanDataStore:
    """Simple JSON-backed storage for user goals and reflections."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DEFAULT_DATA_PATH
        self._data: Dict[str, Any] = {
            "user": {},
            "goals": [],
            "reflections": [],
            "micro_goals": [],
            "last_checkin": None,
        }
        if self.path.exists():
            self._load()

    # public API ---------------------------------------------------------
    @property
    def user(self) -> Dict[str, Any]:
        return self._data["user"]

    @property
    def goals(self) -> List[Goal]:
        return [Goal(**goal) for goal in self._data.get("goals", [])]

    @property
    def reflections(self) -> List[Reflection]:
        return [Reflection(**entry) for entry in self._data.get("reflections", [])]

    @property
    def micro_goals(self) -> List[str]:
        return list(self._data.get("micro_goals", []))

    def set_user_preferences(self, *, name: str, tone: str) -> None:
        self._data["user"] = {
            "name": name,
            "tone": tone,
            "created_at": datetime.utcnow().isoformat(),
        }
        self._persist()

    def upsert_goals(self, goals: List[Goal]) -> None:
        self._data["goals"] = [asdict(goal) for goal in goals[:3]]
        self._persist()

    def add_reflection(self, reflection: Reflection) -> None:
        self._data.setdefault("reflections", []).append(asdict(reflection))
        self._persist()

    def set_micro_goals(self, micro_goals: List[str]) -> None:
        self._data["micro_goals"] = micro_goals
        self._persist()

    def set_last_checkin(self, timestamp: str) -> None:
        self._data["last_checkin"] = timestamp
        self._persist()

    def export(self, output_path: Path) -> None:
        output_path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    # private ------------------------------------------------------------
    def _load(self) -> None:
        try:
            self._data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raise ValueError(
                "Existing HeartPlan storage is corrupted. Please move the file aside "
                "and restart the app."
            ) from None

    def _persist(self) -> None:
        self.path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

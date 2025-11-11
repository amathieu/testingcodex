"""Insight generation and tone-aware coaching for HeartPlan."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, Iterable, List, Sequence

from .storage import Reflection

POSITIVE_WORDS = {
    "excited",
    "energized",
    "happy",
    "playful",
    "hopeful",
    "connected",
    "curious",
    "confident",
    "calm",
    "joyful",
}
NEGATIVE_WORDS = {
    "drained",
    "tired",
    "uncertain",
    "awkward",
    "overwhelmed",
    "anxious",
    "disappointed",
    "confused",
    "lonely",
    "frustrated",
}
NEEDS_WORDS = {
    "space",
    "clarity",
    "reassurance",
    "boundaries",
    "play",
    "depth",
    "patience",
}


@dataclass
class ReflectionAnalysis:
    sentiment_score: float
    dominant_emotions: List[str]
    recurring_themes: List[str]
    clarity_trend: float
    energy_trend: float


def _tokenize(text: str) -> List[str]:
    return [word.strip(".,!?").lower() for word in text.split() if word.strip()]


def analyze_reflections(reflections: Sequence[Reflection]) -> ReflectionAnalysis:
    if not reflections:
        return ReflectionAnalysis(0.0, [], [], 0.0, 0.0)

    sentiment_total = 0
    emotion_counter: Counter[str] = Counter()
    theme_counter: Counter[str] = Counter()
    clarity_scores: List[int] = []
    energy_scores: List[int] = []

    for entry in reflections:
        tokens = _tokenize(" ".join((entry.feelings, entry.standout_moments)))
        positive_hits = sum(token in POSITIVE_WORDS for token in tokens)
        negative_hits = sum(token in NEGATIVE_WORDS for token in tokens)
        sentiment_total += positive_hits - negative_hits
        clarity_scores.append(entry.clarity_score)
        energy_scores.append(entry.energy_level)

        for token in tokens:
            if token in POSITIVE_WORDS or token in NEGATIVE_WORDS:
                emotion_counter[token] += 1
            if token in NEEDS_WORDS:
                theme_counter[token] += 1
        for tag in entry.tags:
            theme_counter[tag.lower()] += 1

    clarity_trend = _calculate_trend(clarity_scores)
    energy_trend = _calculate_trend(energy_scores)

    dominant_emotions = [word for word, _ in emotion_counter.most_common(5)]
    recurring_themes = [word for word, _ in theme_counter.most_common(5)]

    sentiment_score = sentiment_total / max(len(reflections), 1)
    return ReflectionAnalysis(
        sentiment_score=sentiment_score,
        dominant_emotions=dominant_emotions,
        recurring_themes=recurring_themes,
        clarity_trend=clarity_trend,
        energy_trend=energy_trend,
    )


def _calculate_trend(values: Sequence[int]) -> float:
    if len(values) < 2:
        return 0.0
    deltas = [second - first for first, second in zip(values[:-1], values[1:])]
    return sum(deltas) / len(deltas)


def summarize_week(reflections: Sequence[Reflection]) -> Dict[str, str]:
    """Generate a friendly weekly digest."""
    now = datetime.utcnow()
    one_week_ago = now - timedelta(days=7)
    recent = [r for r in reflections if datetime.fromisoformat(r.date) >= one_week_ago]
    analysis = analyze_reflections(recent)

    if not recent:
        return {
            "summary": "No reflections logged this week. Take a moment to capture how you feel!",
            "tone_summary": "neutral",
            "recommendation": "Plan a short check-in date with yourself to clarify what you want to feel next week.",
        }

    tone_summary = "uplifting" if analysis.sentiment_score >= 0 else "grounding"
    recommendation = _build_recommendation(analysis)

    return {
        "summary": (
            "This week's entries highlighted {emotions}. Themes you revisited were {themes}."
        ).format(
            emotions=", ".join(analysis.dominant_emotions) or "emotional variety",
            themes=", ".join(analysis.recurring_themes) or "new territory",
        ),
        "tone_summary": tone_summary,
        "recommendation": recommendation,
    }


def _build_recommendation(analysis: ReflectionAnalysis) -> str:
    if analysis.sentiment_score > 1:
        return "Celebrate the momentum by sharing gratitude with someone you trust."
    if analysis.sentiment_score < -1:
        return (
            "Your reflections sound heavy. Block a recovery evening focused on rest and grounding practices."
        )
    if analysis.energy_trend < 0:
        return "Your energy dipped. Choose a micro-adventure that excites you and schedule it this week."
    if analysis.clarity_trend < 0:
        return "Clarity wants attention. Journal on what a nourishing connection looks like right now."
    return "You're in an exploratory phase—stay curious and note what makes you feel most alive."


def propose_micro_goals(analysis: ReflectionAnalysis) -> List[str]:
    """Suggest small experiments for the user to try."""
    if not analysis.dominant_emotions and not analysis.recurring_themes:
        return ["Log a quick reflection after your next conversation to spot fresh insights."]

    suggestions: List[str] = []
    if analysis.sentiment_score < 0:
        suggestions.append("Set a boundary on response time to protect your energy.")
    if "curious" in analysis.dominant_emotions:
        suggestions.append("Ask one depth-question on your next date to honor your curiosity.")
    if "confident" not in analysis.dominant_emotions:
        suggestions.append("Practice a mirror pep-talk before meeting someone new.")
    if analysis.clarity_trend < 0:
        suggestions.append("Write a 3-line story about the relationship you crave—read it before dates.")
    if "boundaries" in analysis.recurring_themes:
        suggestions.append("Draft one sentence that communicates a boundary with kindness.")

    return suggestions[:3] or ["Celebrate a recent win and record how it felt."]


def tone_adjusted_message(message: str, tone: str) -> str:
    prefix = {
        "gentle": "Let's take a breath—",
        "direct": "Here's the move: ",
        "witty": "Plot twist! ",
    }.get(tone, "")
    return f"{prefix}{message}"


def build_progress_scores(reflections: Sequence[Reflection]) -> Dict[str, float]:
    if not reflections:
        return {"clarity": 0.0, "energy": 0.0, "resilience": 0.0}

    clarity = sum(r.clarity_score for r in reflections) / len(reflections)
    energy = sum(r.energy_level for r in reflections) / len(reflections)
    positive_entries = sum(1 for r in reflections if r.ai_summary.lower().startswith("you felt"))
    resilience = (positive_entries / len(reflections)) * 10
    return {
        "clarity": round(clarity, 2),
        "energy": round(energy, 2),
        "resilience": round(resilience, 2),
    }


def build_affirmations(analysis: ReflectionAnalysis, tone: str) -> List[str]:
    base_affirmations = [
        "You are allowed to want what you want.",
        "Your feelings are intel, not inconveniences.",
        "Tiny shifts create honest momentum.",
    ]
    if analysis.sentiment_score < 0:
        base_affirmations.append("Even slow progress is still movement toward clarity.")
    if analysis.clarity_trend > 0:
        base_affirmations.append("Your inner compass is warming up—trust that direction.")
    return [tone_adjusted_message(text, tone) for text in base_affirmations]

"""Command line interface for the HeartPlan relationship coach."""
from __future__ import annotations

from argparse import ArgumentParser
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from textwrap import dedent
from typing import List, Optional

from .insights import (
    analyze_reflections,
    build_affirmations,
    build_progress_scores,
    propose_micro_goals,
    summarize_week,
    tone_adjusted_message,
)
from .storage import Goal, HeartPlanDataStore, Reflection


@dataclass
class ReflectionInput:
    situation: str
    feelings: str
    standout_moments: str
    energy_level: int
    clarity_score: int
    tags: List[str]


def prompt_user(prompt: str, default: Optional[str] = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{prompt}{suffix}: ").strip()
    return value or (default or "")


def prompt_int(prompt: str, default: int, minimum: int = 1, maximum: int = 10) -> int:
    while True:
        raw = input(f"{prompt} ({minimum}-{maximum}) [{default}]: ").strip()
        if not raw and default is not None:
            return default
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a number.")
            continue
        if minimum <= value <= maximum:
            return value
        print(f"Choose a number between {minimum} and {maximum}.")


def prompt_tags(prompt: str) -> List[str]:
    raw = input(f"{prompt} (comma separated): ").strip()
    return [tag.strip() for tag in raw.split(",") if tag.strip()]


def collect_reflection() -> ReflectionInput:
    print("\nPost-Date Debrief ✨")
    situation = prompt_user("What did you explore or notice?", "Coffee date")
    feelings = prompt_user("How did you feel during or after?", "Curious and a bit nervous")
    standout = prompt_user("What stood out?", "We connected over travel stories")
    energy = prompt_int("Energy level", default=6)
    clarity = prompt_int("Clarity about what you want", default=5)
    tags = prompt_tags("Any themes or tags")
    return ReflectionInput(situation, feelings, standout, energy, clarity, tags)


def build_ai_summary(reflection: ReflectionInput, tone: str) -> str:
    emotional_tone = "steady" if reflection.clarity_score >= 5 else "in flux"
    if reflection.energy_level >= 7:
        highlight = "energized"
    elif reflection.energy_level <= 3:
        highlight = "drained"
    else:
        highlight = "reflective"
    message = (
        f"You felt {highlight} while noticing {reflection.standout_moments.lower()}. "
        f"Your clarity is {emotional_tone}; explore how those feelings guide your next step."
    )
    return tone_adjusted_message(message, tone)


def ensure_user_profile(store: HeartPlanDataStore) -> None:
    if store.user:
        return
    print("Welcome to HeartPlan 💗 Let's anchor your intentions.")
    name = prompt_user("What should HeartPlan call you?", "Alex")
    tone = ""
    while tone not in {"gentle", "direct", "witty"}:
        tone = prompt_user("Preferred coaching tone (gentle/direct/witty)", "gentle").lower()
    store.set_user_preferences(name=name, tone=tone)
    setup_goals(store)


def setup_goals(store: HeartPlanDataStore) -> None:
    print("\nDating Goal Setup 🎯")
    goals: List[Goal] = []
    while len(goals) < 3:
        title = prompt_user("Goal title", "Feel more confident")
        focus = prompt_user("Focus area", "Confidence")
        motivation = prompt_user("Why does this matter?", "I want to trust my voice")
        goals.append(
            Goal(
                title=title,
                focus_area=focus,
                motivation=motivation,
                created_at=datetime.utcnow().isoformat(),
            )
        )
        more = prompt_user("Add another goal? (y/n)", "n").lower()
        if more != "y":
            break
    store.upsert_goals(goals)
    print("Goals saved. You can revisit them anytime from the menu.")


def log_reflection(store: HeartPlanDataStore) -> None:
    ensure_user_profile(store)
    entry = collect_reflection()
    tone = store.user.get("tone", "gentle")
    ai_summary = build_ai_summary(entry, tone)
    reflection = Reflection(
        date=datetime.utcnow().isoformat(),
        situation=entry.situation,
        feelings=entry.feelings,
        standout_moments=entry.standout_moments,
        energy_level=entry.energy_level,
        clarity_score=entry.clarity_score,
        tags=entry.tags,
        ai_summary=ai_summary,
        tone=tone,
    )
    store.add_reflection(reflection)
    print("\nHeartPlan Insight 💡")
    print(ai_summary)


def review_goals(store: HeartPlanDataStore) -> None:
    ensure_user_profile(store)
    print("\nYour Goals")
    for index, goal in enumerate(store.goals, start=1):
        print(f"{index}. {goal.title} — Focus: {goal.focus_area}")
        print(f"   Motivation: {goal.motivation}\n")
    if not store.goals:
        print("No goals yet. Let's create one now.")
        setup_goals(store)


def refresh_micro_goals(store: HeartPlanDataStore) -> None:
    analysis = analyze_reflections(store.reflections)
    suggestions = propose_micro_goals(analysis)
    store.set_micro_goals(suggestions)
    print("\nCoach Mode 🎧")
    for suggestion in suggestions:
        print(f"- {tone_adjusted_message(suggestion, store.user.get('tone', 'gentle'))}")


def show_weekly_summary(store: HeartPlanDataStore) -> None:
    digest = summarize_week(store.reflections)
    print("\nWeekly Emotional Check-in")
    print(digest["summary"])
    print(f"Tone: {digest['tone_summary']}")
    print(tone_adjusted_message(digest["recommendation"], store.user.get("tone", "gentle")))


def show_progress_dashboard(store: HeartPlanDataStore) -> None:
    scores = build_progress_scores(store.reflections)
    print("\nProgress Dashboard 📊")
    for label, value in scores.items():
        bar = "█" * int(round(value))
        print(f"{label.title():<12}: {value:>4} {bar}")


def export_insights(store: HeartPlanDataStore, output: Path) -> None:
    store.export(output)
    print(f"Insights exported to {output}")


def show_affirmations(store: HeartPlanDataStore) -> None:
    analysis = analyze_reflections(store.reflections)
    tone = store.user.get("tone", "gentle")
    affirmations = build_affirmations(analysis, tone)
    print("\nHeartPlan Affirmations 🌱")
    for line in affirmations:
        print(f"- {line}")


def menu_loop(store: HeartPlanDataStore) -> None:
    actions = {
        "1": ("Review or edit goals", review_goals),
        "2": ("Log a post-date reflection", log_reflection),
        "3": ("View weekly emotional check-in", show_weekly_summary),
        "4": ("Refresh coach micro-goals", refresh_micro_goals),
        "5": ("View progress dashboard", show_progress_dashboard),
        "6": ("Hear affirmations", show_affirmations),
        "7": ("Export insights", None),
        "8": ("Exit", None),
    }

    while True:
        print(
            dedent(
                """
                \nHeartPlan Menu
                1. Review or edit goals
                2. Log a post-date reflection
                3. View weekly emotional check-in
                4. Refresh coach micro-goals
                5. View progress dashboard
                6. Hear affirmations
                7. Export insights
                8. Exit
                """
            )
        )
        choice = input("Select an option: ").strip()
        if choice == "8":
            print("See you soon. Keep listening to your heart.")
            break
        if choice == "7":
            path = prompt_user("Where should we save the export?", "heartplan_export.json")
            export_insights(store, Path(path))
            continue
        action = actions.get(choice)
        if not action:
            print("Try selecting one of the menu options.")
            continue
        handler = action[1]
        if handler:
            handler(store)


def parse_args() -> ArgumentParser:
    parser = ArgumentParser(description="HeartPlan - Date with intention")
    parser.add_argument(
        "--data",
        type=Path,
        default=None,
        help="Optional path for the HeartPlan storage file.",
    )
    parser.add_argument(
        "--export",
        type=Path,
        help="Export current insights and exit.",
    )
    parser.add_argument(
        "--show-dashboard",
        action="store_true",
        help="Print the progress dashboard and exit.",
    )
    return parser


def run_cli(args: Optional[List[str]] = None) -> None:
    parser = parse_args()
    namespace = parser.parse_args(args=args)
    store = HeartPlanDataStore(path=namespace.data)
    ensure_user_profile(store)

    if namespace.export:
        export_insights(store, namespace.export)
        return

    if namespace.show_dashboard:
        show_progress_dashboard(store)
        return

    menu_loop(store)


if __name__ == "__main__":
    run_cli()

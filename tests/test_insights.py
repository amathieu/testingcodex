from datetime import datetime, timedelta

from heartplan.insights import analyze_reflections, build_progress_scores, summarize_week
from heartplan.storage import Reflection


def make_reflection(**kwargs):
    base = dict(
        date=datetime.utcnow().isoformat(),
        situation="Coffee date",
        feelings="I felt excited and curious",
        standout_moments="We laughed about travel",
        energy_level=7,
        clarity_score=6,
        tags=["chemistry"],
        ai_summary="You felt energized.",
        tone="gentle",
    )
    base.update(kwargs)
    return Reflection(**base)


def test_analyze_reflections_identifies_positive_emotions():
    reflections = [make_reflection() for _ in range(3)]
    analysis = analyze_reflections(reflections)
    assert "excited" in analysis.dominant_emotions
    assert analysis.sentiment_score > 0


def test_progress_scores_average_metrics():
    reflections = [make_reflection(clarity_score=5, energy_level=8) for _ in range(2)]
    scores = build_progress_scores(reflections)
    assert scores["clarity"] == 5.0
    assert scores["energy"] == 8.0


def test_summarize_week_handles_no_recent_entries():
    old_date = datetime.utcnow() - timedelta(days=10)
    reflections = [make_reflection(date=old_date.isoformat())]
    summary = summarize_week(reflections)
    assert summary["tone_summary"] == "neutral"
